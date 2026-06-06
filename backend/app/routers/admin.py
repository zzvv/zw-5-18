from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.dependencies import require_role, get_current_user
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

@router.get("/grade-unlock-requests", response_model=List[schemas.GradeUnlockRequestOut])
def list_grade_unlock_requests(status: str = None, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    q = db.query(models.GradeUnlockRequest)
    if status:
        q = q.filter(models.GradeUnlockRequest.status == status)
    reqs = q.order_by(models.GradeUnlockRequest.created_at.desc()).all()
    result = []
    for r in reqs:
        g = db.query(models.Grade).filter(models.Grade.id == r.grade_id).first()
        student = db.query(models.User).filter(models.User.id == g.student_id).first() if g else None
        course = db.query(models.Course).filter(models.Course.id == g.course_id).first() if g else None
        requester = db.query(models.User).filter(models.User.id == r.requester_id).first()
        reviewer = db.query(models.User).filter(models.User.id == r.reviewer_id).first() if r.reviewer_id else None
        result.append(schemas.GradeUnlockRequestOut(
            id=r.id,
            grade_id=r.grade_id,
            requester_id=r.requester_id,
            requester_name=requester.real_name or requester.username if requester else None,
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

@router.post("/grade-unlock-requests/review", response_model=schemas.GradeUnlockRequestOut)
def review_grade_unlock_request(data: schemas.GradeUnlockRequestReview, db: Session = Depends(get_db), current_user: models.User = Depends(require_role("admin"))):
    req = db.query(models.GradeUnlockRequest).filter(models.GradeUnlockRequest.id == data.request_id).first()
    if not req:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="申请记录不存在")
    if req.status != "pending":
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="该申请已处理")
    req.status = "approved" if data.approved else "rejected"
    req.reviewer_id = current_user.id
    req.review_reason = data.review_reason
    req.reviewed_at = datetime.now()
    if data.approved:
        grade = db.query(models.Grade).filter(models.Grade.id == req.grade_id).first()
        if grade:
            grade.status = "draft"
    db.commit()
    db.refresh(req)
    g = db.query(models.Grade).filter(models.Grade.id == req.grade_id).first()
    student = db.query(models.User).filter(models.User.id == g.student_id).first() if g else None
    course = db.query(models.Course).filter(models.Course.id == g.course_id).first() if g else None
    requester = db.query(models.User).filter(models.User.id == req.requester_id).first()
    reviewer = db.query(models.User).filter(models.User.id == req.reviewer_id).first() if req.reviewer_id else None
    return schemas.GradeUnlockRequestOut(
        id=req.id,
        grade_id=req.grade_id,
        requester_id=req.requester_id,
        requester_name=requester.real_name or requester.username if requester else None,
        reason=req.reason,
        status=req.status,
        reviewer_id=req.reviewer_id,
        reviewer_name=reviewer.real_name or reviewer.username if reviewer else None,
        review_reason=req.review_reason,
        reviewed_at=req.reviewed_at,
        student_name=student.real_name or student.username if student else None,
        course_name=course.name if course else None,
        created_at=req.created_at
    )
