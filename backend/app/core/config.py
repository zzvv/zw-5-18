from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Course Selection System"
    DATABASE_URL: str = "mysql+pymysql://root:root@localhost:3306/course_db?charset=utf8mb4"
    SECRET_KEY: str = "course-selection-secret-key-2024-very-long-and-secure"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    class Config:
        env_file = ".env"

settings = Settings()
