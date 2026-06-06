from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from decimal import Decimal

class UserBase(BaseModel):
    username: str
    real_name: Optional[str] = None
    student_id: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role: str = "student"

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class LoginForm(BaseModel):
    username: str
    password: str

class TokenOut(BaseModel):
    token: str
    user: UserOut

class CourseBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    credit: Decimal = 2.0
    capacity: int = 50
    teacher_id: int
    schedule_day: Optional[str] = None
    schedule_time: Optional[str] = None
    location: Optional[str] = None
    status: str = "open"

class CourseOut(CourseBase):
    id: int
    enrolled: int
    teacher_name: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

class EnrollmentOut(BaseModel):
    id: int
    student_id: int
    course_id: int
    status: str
    enrolled_at: datetime
    class Config:
        from_attributes = True

class MyCourseOut(BaseModel):
    id: int
    course_id: int
    code: str
    name: str
    credit: Decimal
    teacher_name: str
    schedule_day: str
    schedule_time: str
    location: str
    status: str
    enrolled_at: datetime

class GradeBase(BaseModel):
    regular_score: Optional[Decimal] = None
    midterm_score: Optional[Decimal] = None
    final_score: Optional[Decimal] = None

class GradeOut(GradeBase):
    id: int
    student_id: int
    course_id: int
    total_score: Optional[Decimal] = None
    gpa: Optional[Decimal] = None
    status: str
    published_at: Optional[datetime] = None
    created_at: datetime
    class Config:
        from_attributes = True

class GradeInput(BaseModel):
    student_id: int
    course_id: int
    regular_score: Optional[Decimal] = None
    midterm_score: Optional[Decimal] = None
    final_score: Optional[Decimal] = None

class GradePublishInput(BaseModel):
    grade_id: int

class GradeUnlockRequestCreate(BaseModel):
    grade_id: int
    reason: str

class GradeUnlockRequestReview(BaseModel):
    request_id: int
    approved: bool
    review_reason: Optional[str] = None

class GradeUnlockRequestOut(BaseModel):
    id: int
    grade_id: int
    requester_id: int
    requester_name: Optional[str] = None
    reason: str
    status: str
    reviewer_id: Optional[int] = None
    reviewer_name: Optional[str] = None
    review_reason: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    student_name: Optional[str] = None
    course_name: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

class TranscriptItem(BaseModel):
    course_name: str
    credit: Decimal
    total_score: Decimal
    gpa: Decimal

class TranscriptOut(BaseModel):
    student_id: int
    student_name: str
    total_credits: Decimal
    gpa: Decimal
    courses: List[TranscriptItem]

class StatsOut(BaseModel):
    student_count: int
    teacher_count: int
    course_count: int
    enrollment_count: int
    today_enrollments: int
