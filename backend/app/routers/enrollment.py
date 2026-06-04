from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_user, require_role
from app import models, schemas

router = APIRouter(prefix="/enrollments", tags=["选课"])

@router.post("/enroll/{course_id}")
def enroll(course_id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="仅学生可选课")
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    if course.status != "open":
        raise HTTPException(status_code=400, detail="课程不可选")
    if course.enrolled >= course.capacity:
        raise HTTPException(status_code=400, detail="课程已满")
    existing = db.query(models.Enrollment).filter(
        models.Enrollment.student_id == current_user.id,
        models.Enrollment.course_id == course_id,
        models.Enrollment.status.in_(["enrolled", "completed"])
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="已选修该课程")
    # conflict check
    my_enrollments = db.query(models.Enrollment).filter(
        models.Enrollment.student_id == current_user.id,
        models.Enrollment.status == "enrolled"
    ).all()
    for e in my_enrollments:
        c = db.query(models.Course).filter(models.Course.id == e.course_id).first()
        if c and c.schedule_day == course.schedule_day and c.schedule_time == course.schedule_time:
            raise HTTPException(status_code=400, detail=f"与课程 {c.name} 时间冲突")
    enrollment = models.Enrollment(student_id=current_user.id, course_id=course_id)
    db.add(enrollment)
    course.enrolled += 1
    if course.enrolled >= course.capacity:
        course.status = "full"
    db.commit()
    return {"message": "选课成功"}

@router.post("/drop/{course_id}")
def drop_course(course_id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="仅学生可退课")
    enrollment = db.query(models.Enrollment).filter(
        models.Enrollment.student_id == current_user.id,
        models.Enrollment.course_id == course_id,
        models.Enrollment.status == "enrolled"
    ).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="未选修该课程")
    enrollment.status = "dropped"
    enrollment.dropped_at = datetime.now()
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if course:
        course.enrolled = max(0, course.enrolled - 1)
        if course.status == "full":
            course.status = "open"
    db.commit()
    return {"message": "退课成功"}

@router.get("/my", response_model=List[schemas.MyCourseOut])
def my_courses(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    enrollments = db.query(models.Enrollment).filter(
        models.Enrollment.student_id == current_user.id,
        models.Enrollment.status.in_(["enrolled", "completed"])
    ).order_by(models.Enrollment.enrolled_at.desc()).all()
    result = []
    for e in enrollments:
        c = db.query(models.Course).filter(models.Course.id == e.course_id).first()
        if c:
            result.append(schemas.MyCourseOut(
                id=e.id,
                course_id=c.id,
                code=c.code,
                name=c.name,
                credit=c.credit,
                teacher_name=c.teacher.real_name if c.teacher else "",
                schedule_day=c.schedule_day or "",
                schedule_time=c.schedule_time or "",
                location=c.location or "",
                status=e.status,
                enrolled_at=e.enrolled_at
            ))
    return result

from datetime import datetime
