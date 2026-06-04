import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'deps'))
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routers import auth, course, enrollment, grade, teacher, admin

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Course Selection System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(course.router, prefix="/api")
app.include_router(enrollment.router, prefix="/api")
app.include_router(grade.router, prefix="/api")
app.include_router(teacher.router, prefix="/api")
app.include_router(admin.router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Course Selection System API"}
