from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_user, require_role
from app import models, schemas

router = APIRouter(prefix="/courses", tags=["课程"])

@router.get("", response_model=List[schemas.CourseOut])
def list_courses(status: str = None, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    q = db.query(models.Course)
    if status:
        q = q.filter(models.Course.status == status)
    courses = q.order_by(models.Course.code).all()
    result = []
    for c in courses:
        data = schemas.CourseOut.model_validate(c)
        data.teacher_name = c.teacher.real_name if c.teacher else None
        result.append(data)
    return result

@router.get("/{id}", response_model=schemas.CourseOut)
def get_course(id: int, db: Session = Depends(get_db)):
    c = db.query(models.Course).filter(models.Course.id == id).first()
    if not c:
        raise HTTPException(status_code=404, detail="课程不存在")
    data = schemas.CourseOut.model_validate(c)
    data.teacher_name = c.teacher.real_name if c.teacher else None
    return data

@router.post("", response_model=schemas.CourseOut)
def create_course(data: schemas.CourseBase, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    course = models.Course(**data.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    data_out = schemas.CourseOut.model_validate(course)
    data_out.teacher_name = course.teacher.real_name if course.teacher else None
    return data_out

@router.put("/{id}", response_model=schemas.CourseOut)
def update_course(id: int, data: schemas.CourseBase, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    course = db.query(models.Course).filter(models.Course.id == id).first()
    for k, v in data.model_dump().items():
        setattr(course, k, v)
    db.commit()
    db.refresh(course)
    data_out = schemas.CourseOut.model_validate(course)
    data_out.teacher_name = course.teacher.real_name if course.teacher else None
    return data_out

@router.delete("/{id}")
def delete_course(id: int, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    db.query(models.Course).filter(models.Course.id == id).delete()
    db.commit()
    return {"message": "删除成功"}
