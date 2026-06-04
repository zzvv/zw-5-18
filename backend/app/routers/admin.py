from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies import require_role
from app import models, schemas
from datetime import datetime

router = APIRouter(prefix="/admin", tags=["管理"])

@router.get("/stats", response_model=schemas.StatsOut)
def get_stats(db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    students = db.query(models.User).filter(models.User.role == "student").count()
    teachers = db.query(models.User).filter(models.User.role == "teacher").count()
    courses = db.query(models.Course).count()
    enrollments = db.query(models.Enrollment).filter(models.Enrollment.status == "enrolled").count()
    today_enroll = db.query(models.Enrollment).filter(models.Enrollment.enrolled_at >= today).count()
    return {
        "student_count": students,
        "teacher_count": teachers,
        "course_count": courses,
        "enrollment_count": enrollments,
        "today_enrollments": today_enroll
    }

@router.get("/users")
def list_users(role: str = None, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    q = db.query(models.User)
    if role:
        q = q.filter(models.User.role == role)
    return q.order_by(models.User.id.desc()).all()
