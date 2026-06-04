from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, create_access_token, get_password_hash
from app.dependencies import get_current_user
from app import models, schemas

router = APIRouter(prefix="/auth", tags=["认证"])

@router.post("/login", response_model=schemas.TokenOut)
def login(form: schemas.LoginForm, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form.username).first()
    if not user or not verify_password(form.password, user.password):
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="账号已被禁用")
    token = create_access_token({"sub": str(user.id), "role": user.role})
    return {"token": token, "user": user}

@router.post("/register", response_model=schemas.UserOut)
def register(form: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.username == form.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = models.User(
        username=form.username,
        password=get_password_hash(form.password),
        real_name=form.real_name,
        student_id=form.student_id,
        phone=form.phone,
        email=form.email,
        role=form.role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.get("/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user
