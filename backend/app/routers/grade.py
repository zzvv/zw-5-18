from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_user, require_role
from app import models, schemas

router = APIRouter(prefix="/grades", tags=["成绩"])

@router.post("", response_model=schemas.GradeOut)
def create_or_update_grade(data: schemas.GradeInput, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="仅教师或管理员可录入成绩")
    course = db.query(models.Course).filter(models.Course.id == data.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="只能录入自己所授课程的成绩")
    enrollment = db.query(models.Enrollment).filter(
        models.Enrollment.student_id == data.student_id,
        models.Enrollment.course_id == data.course_id,
        models.Enrollment.status.in_(["enrolled", "completed"])
    ).first()
    if not enrollment:
        raise HTTPException(status_code=400, detail="该学生未选修此课程")
    total = 0.0
    count = 0
    for s in [data.regular_score, data.midterm_score, data.final_score]:
        if s is not None:
            total += float(s)
            count += 1
    total_score = round(total / count, 2) if count > 0 else None
    gpa = round(total_score / 10 - 5, 2) if total_score else None
    if gpa and gpa < 0:
        gpa = 0
    grade = db.query(models.Grade).filter(
        models.Grade.student_id == data.student_id,
        models.Grade.course_id == data.course_id
    ).first()
    if grade:
        grade.regular_score = data.regular_score
        grade.midterm_score = data.midterm_score
        grade.final_score = data.final_score
        grade.total_score = total_score
        grade.gpa = gpa
    else:
        grade = models.Grade(
            student_id=data.student_id,
            course_id=data.course_id,
            enrollment_id=enrollment.id,
            regular_score=data.regular_score,
            midterm_score=data.midterm_score,
            final_score=data.final_score,
            total_score=total_score,
            gpa=gpa
        )
        db.add(grade)
    enrollment.status = "completed"
    db.commit()
    db.refresh(grade)
    return grade

@router.get("/my", response_model=List[schemas.GradeOut])
def my_grades(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="仅学生可查看")
    return db.query(models.Grade).filter(models.Grade.student_id == current_user.id).order_by(models.Grade.created_at.desc()).all()

@router.get("/transcript", response_model=schemas.TranscriptOut)
def transcript(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="仅学生可查看")
    grades = db.query(models.Grade).filter(models.Grade.student_id == current_user.id).all()
    courses = []
    total_credits = 0.0
    total_gpa_points = 0.0
    for g in grades:
        c = db.query(models.Course).filter(models.Course.id == g.course_id).first()
        if c and g.total_score is not None and g.gpa is not None:
            courses.append(schemas.TranscriptItem(
                course_name=c.name,
                credit=c.credit,
                total_score=g.total_score,
                gpa=g.gpa
            ))
            total_credits += float(c.credit)
            total_gpa_points += float(c.credit) * float(g.gpa)
    gpa = round(total_gpa_points / total_credits, 2) if total_credits > 0 else 0.0
    return schemas.TranscriptOut(
        student_id=current_user.id,
        student_name=current_user.real_name or current_user.username,
        total_credits=round(total_credits, 1),
        gpa=gpa,
        courses=courses
    )

@router.get("/course/{course_id}")
def course_grades(course_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="权限不足")
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="只能查看自己所授课程的成绩")
    grades = db.query(models.Grade).filter(models.Grade.course_id == course_id).all()
    result = []
    for g in grades:
        student = db.query(models.User).filter(models.User.id == g.student_id).first()
        result.append({
            "id": g.id,
            "student_id": g.student_id,
            "student_name": student.real_name if student else "",
            "student_id_card": student.student_id if student else "",
            "regular_score": g.regular_score,
            "midterm_score": g.midterm_score,
            "final_score": g.final_score,
            "total_score": g.total_score,
            "gpa": g.gpa
        })
    return result
