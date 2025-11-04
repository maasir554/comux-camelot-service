"""Application configuration settings."""

from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    app_name: str = "Comux Camelot Service"
    app_version: str = "1.0.0"
    env: str = "development"
    log_level: str = "info"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    security_key: Optional[str] = None  # Security key for API authentication
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
