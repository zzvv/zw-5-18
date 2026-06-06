from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.core.database import get_db
from app.dependencies import get_current_user, require_role
from app import models, schemas

router = APIRouter(prefix="/grades", tags=["成绩"])

def _calc_scores(regular_score, midterm_score, final_score):
    total = 0.0
    count = 0
    for s in [regular_score, midterm_score, final_score]:
        if s is not None:
            total += float(s)
            count += 1
    total_score = round(total / count, 2) if count > 0 else None
    gpa = round(total_score / 10 - 5, 2) if total_score else None
    if gpa and gpa < 0:
        gpa = 0
    return total_score, gpa

@router.post("/save", response_model=schemas.GradeOut)
def save_grade_draft(data: schemas.GradeInput, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="仅教师或管理员可操作")
    course = db.query(models.Course).filter(models.Course.id == data.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="只能操作自己所授课程的成绩")
    enrollment = db.query(models.Enrollment).filter(
        models.Enrollment.student_id == data.student_id,
        models.Enrollment.course_id == data.course_id,
        models.Enrollment.status.in_(["enrolled", "completed"])
    ).first()
    if not enrollment:
        raise HTTPException(status_code=400, detail="该学生未选修此课程")
    total_score, gpa = _calc_scores(data.regular_score, data.midterm_score, data.final_score)
    grade = db.query(models.Grade).filter(
        models.Grade.student_id == data.student_id,
        models.Grade.course_id == data.course_id
    ).first()
    if grade:
        if grade.status == "frozen":
            raise HTTPException(status_code=400, detail="该成绩已冻结，如需修改请向管理员申请解锁")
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
            gpa=gpa,
            status="draft"
        )
        db.add(grade)
    db.commit()
    db.refresh(grade)
    return grade

@router.post("/publish", response_model=schemas.GradeOut)
def publish_grade(data: schemas.GradePublishInput, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="仅教师或管理员可操作")
    grade = db.query(models.Grade).filter(models.Grade.id == data.grade_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="成绩记录不存在")
    course = db.query(models.Course).filter(models.Course.id == grade.course_id).first()
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="只能发布自己所授课程的成绩")
    if grade.status not in ["draft", "published"]:
        raise HTTPException(status_code=400, detail="当前状态不可发布")
    if grade.total_score is None:
        raise HTTPException(status_code=400, detail="请先录入至少一项成绩再发布")
    grade.status = "frozen"
    grade.published_at = datetime.now()
    enrollment = db.query(models.Enrollment).filter(models.Enrollment.id == grade.enrollment_id).first()
    if enrollment:
        enrollment.status = "completed"
    db.commit()
    db.refresh(grade)
    return grade

@router.post("/unlock-request", response_model=schemas.GradeUnlockRequestOut)
def create_unlock_request(data: schemas.GradeUnlockRequestCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="权限不足")
    grade = db.query(models.Grade).filter(models.Grade.id == data.grade_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="成绩记录不存在")
    course = db.query(models.Course).filter(models.Course.id == grade.course_id).first()
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="只能申请自己所授课程的成绩解锁")
    if grade.status != "frozen":
        raise HTTPException(status_code=400, detail="该成绩未冻结，无需解锁")
    existing = db.query(models.GradeUnlockRequest).filter(
        models.GradeUnlockRequest.grade_id == data.grade_id,
        models.GradeUnlockRequest.status == "pending"
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="已有待审批的解锁申请")
    req = models.GradeUnlockRequest(
        grade_id=data.grade_id,
        requester_id=current_user.id,
        reason=data.reason,
        status="pending"
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req

@router.get("/unlock-requests/my", response_model=List[schemas.GradeUnlockRequestOut])
def my_unlock_requests(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    reqs = db.query(models.GradeUnlockRequest).filter(
        models.GradeUnlockRequest.requester_id == current_user.id
    ).order_by(models.GradeUnlockRequest.created_at.desc()).all()
    result = []
    for r in reqs:
        g = db.query(models.Grade).filter(models.Grade.id == r.grade_id).first()
        student = db.query(models.User).filter(models.User.id == g.student_id).first() if g else None
        course = db.query(models.Course).filter(models.Course.id == g.course_id).first() if g else None
        reviewer = db.query(models.User).filter(models.User.id == r.reviewer_id).first() if r.reviewer_id else None
        result.append(schemas.GradeUnlockRequestOut(
            id=r.id,
            grade_id=r.grade_id,
            requester_id=r.requester_id,
            requester_name=current_user.real_name or current_user.username,
            reason=r.reason,
            status=r.status,
            reviewer_id=r.reviewer_id,
            reviewer_name=reviewer.real_name or reviewer.username if reviewer else None,
            review_reason=r.review_reason,
            reviewed_at=r.reviewed_at,
            student_name=student.real_name or student.username if student else None,
            course_name=course.name if course else None,
            created_at=r.created_at
        ))
    return result

@router.get("/my", response_model=List[schemas.GradeOut])
def my_grades(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="仅学生可查看")
    return db.query(models.Grade).filter(
        models.Grade.student_id == current_user.id,
        models.Grade.status.in_(["published", "frozen"])
    ).order_by(models.Grade.created_at.desc()).all()

@router.get("/transcript", response_model=schemas.TranscriptOut)
def transcript(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="仅学生可查看")
    grades = db.query(models.Grade).filter(
        models.Grade.student_id == current_user.id,
        models.Grade.status.in_(["published", "frozen"])
    ).all()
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
            "gpa": g.gpa,
            "status": g.status,
            "published_at": g.published_at
        })
    return result
