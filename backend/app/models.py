from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, DECIMAL, Boolean, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    real_name = Column(String(50))
    student_id = Column(String(50), unique=True)
    phone = Column(String(20))
    email = Column(String(100))
    role = Column(Enum("admin", "teacher", "student"), default="student")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

class Course(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    credit = Column(DECIMAL(3, 1), default=2.0)
    capacity = Column(Integer, default=50)
    enrolled = Column(Integer, default=0)
    teacher_id = Column(Integer, ForeignKey("users.id"))
    schedule_day = Column(String(20))
    schedule_time = Column(String(50))
    location = Column(String(100))
    status = Column(Enum("open", "closed", "full"), default="open")
    created_at = Column(DateTime, default=datetime.now)
    teacher = relationship("User", foreign_keys=[teacher_id])

class Enrollment(Base):
    __tablename__ = "enrollments"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    course_id = Column(Integer, ForeignKey("courses.id"))
    status = Column(Enum("enrolled", "dropped", "completed"), default="enrolled")
    enrolled_at = Column(DateTime, default=datetime.now)
    dropped_at = Column(DateTime)
    __table_args__ = (UniqueConstraint("student_id", "course_id", name="uix_student_course"),)

class Grade(Base):
    __tablename__ = "grades"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    course_id = Column(Integer, ForeignKey("courses.id"))
    enrollment_id = Column(Integer, ForeignKey("enrollments.id"))
    regular_score = Column(DECIMAL(5, 2))
    midterm_score = Column(DECIMAL(5, 2))
    final_score = Column(DECIMAL(5, 2))
    total_score = Column(DECIMAL(5, 2))
    gpa = Column(DECIMAL(3, 2))
    status = Column(Enum("draft", "published", "frozen"), default="draft")
    published_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class GradeUnlockRequest(Base):
    __tablename__ = "grade_unlock_requests"
    id = Column(Integer, primary_key=True, index=True)
    grade_id = Column(Integer, ForeignKey("grades.id"), nullable=False)
    requester_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(Enum("pending", "approved", "rejected"), default="pending")
    reviewer_id = Column(Integer, ForeignKey("users.id"))
    review_reason = Column(Text)
    reviewed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
