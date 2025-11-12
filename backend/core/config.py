"""
Application configuration using Pydantic v2
Fully compatible with .env and structured settings
"""

from pathlib import Path
from typing import List, Optional

# Dành cho Pydantic v2
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


# ==============================
# 1️⃣ Cấu hình từng nhóm riêng
# ==============================

class DatabaseSettings(BaseSettings):
    """Database configuration"""
    host: str = Field(default="localhost", env="DB_HOST")
    port: int = Field(default=3306, env="DB_PORT")
    user: str = Field(default="root", env="DB_USER")
    password: str = Field(default="", env="DB_PASSWORD")
    database: str = Field(default="python_project", env="DB_NAME")
    charset: str = Field(default="utf8mb4", env="DB_CHARSET")

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "allow"}


class APISettings(BaseSettings):
    """API configuration"""
    # General API metadata used by FastAPI app
    title: str = Field(default="Attendance System API", env="API_TITLE")
    version: str = Field(default="0.1.0", env="API_VERSION")
    description: str = Field(default="Smart face attendance API", env="API_DESCRIPTION")
    host: str = Field(default="127.0.0.1", env="API_HOST")
    port: int = Field(default=8000, env="API_PORT")

    # Security / CORS
    secret_key: str = Field(default="your-secret-key", env="SECRET_KEY")
    allowed_origins: List[str] = Field(default=["*"], env="ALLOWED_ORIGINS")

    @field_validator("allowed_origins", mode="before")
    def split_origins(cls, v):
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "allow"}


class ModelSettings(BaseSettings):
    """Face recognition model"""
    model_name: str = Field(default="Facenet", env="MODEL_NAME")
    confidence_threshold: float = Field(default=0.6, env="CONFIDENCE_THRESHOLD")
    max_face_distance: float = Field(default=0.6, env="MAX_FACE_DISTANCE")

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "allow"}


class FileSettings(BaseSettings):
    """Upload directories and file rules"""
    upload_dir: Path = Field(default=Path("uploads"), env="UPLOAD_DIR")
    student_images_dir: Path = Field(default=Path("uploads/student_images"), env="STUDENT_IMAGES_DIR")
    attendance_images_dir: Path = Field(default=Path("uploads/attendance_images"), env="ATTENDANCE_IMAGES_DIR")
    max_file_size: int = Field(default=10 * 1024 * 1024, env="MAX_FILE_SIZE")
    allowed_extensions: List[str] = Field(default=["jpg", "jpeg", "png"], env="ALLOWED_EXTENSIONS")

    @field_validator("allowed_extensions", mode="before")
    def split_exts(cls, v):
        if isinstance(v, str):
            return [i.strip().lower() for i in v.split(",")]
        return v

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "allow"}


class JWTSettings(BaseSettings):
    """JWT authentication"""
    secret_key: str = Field(default="your-secret-key", env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=43200, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "allow"}


class LogSettings(BaseSettings):
    """Logging configuration"""
    level: str = Field(default="INFO", env="LOG_LEVEL")
    format: str = Field(default="text", env="LOG_FORMAT")

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "allow"}


# ==============================
# 2️⃣ Gộp lại thành Settings chính
# ==============================

class Settings(BaseSettings):
    """Centralized application settings"""
    environment: str = Field(default="development", env="ENVIRONMENT")

    db: DatabaseSettings = DatabaseSettings()
    api: APISettings = APISettings()
    model: ModelSettings = ModelSettings()
    files: FileSettings = FileSettings()
    jwt: JWTSettings = JWTSettings()
    logs: LogSettings = LogSettings()

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "allow"}


# ==============================
# 3️⃣ Instance toàn cục
# ==============================
settings = Settings()
