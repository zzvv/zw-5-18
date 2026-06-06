from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_user, require_role
from app import models, schemas

router = APIRouter(prefix="/teacher", tags=["教师"])

@router.get("/courses", response_model=List[schemas.CourseOut])
def my_courses(current_user: models.User = Depends(require_role("teacher", "admin")), db: Session = Depends(get_db)):
    courses = db.query(models.Course).filter(models.Course.teacher_id == current_user.id).order_by(models.Course.code).all()
    result = []
    for c in courses:
        data = schemas.CourseOut.model_validate(c)
        data.teacher_name = c.teacher.real_name if c.teacher else None
        result.append(data)
    return result

@router.get("/courses/{course_id}/students")
def course_students(course_id: int, current_user: models.User = Depends(require_role("teacher", "admin")), db: Session = Depends(get_db)):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="只能查看自己所授课程")
    enrollments = db.query(models.Enrollment).filter(
        models.Enrollment.course_id == course_id,
        models.Enrollment.status.in_(["enrolled", "completed"])
    ).all()
    result = []
    for e in enrollments:
        student = db.query(models.User).filter(models.User.id == e.student_id).first()
        if student:
            grade = db.query(models.Grade).filter(
                models.Grade.student_id == student.id,
                models.Grade.course_id == course_id
            ).first()
            result.append({
                "id": student.id,
                "student_id": student.student_id,
                "real_name": student.real_name,
                "phone": student.phone,
                "enrolled_at": e.enrolled_at,
                "status": e.status,
                "grade": grade.total_score if grade else None,
                "grade_id": grade.id if grade else None,
                "grade_status": grade.status if grade else None,
                "regular_score": grade.regular_score if grade else None,
                "midterm_score": grade.midterm_score if grade else None,
                "final_score": grade.final_score if grade else None,
                "total_score": grade.total_score if grade else None,
                "gpa": grade.gpa if grade else None
            })
    return result

from fastapi import HTTPException
