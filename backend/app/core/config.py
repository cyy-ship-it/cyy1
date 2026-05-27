"""Application configuration using pydantic-settings."""

import secrets

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Smart Learning System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database (default to SQLite for development)
    DATABASE_URL: str = "sqlite+aiosqlite:///./smart_learning.db"
    DATABASE_URL_SYNC: str = "sqlite:///./smart_learning.db"

    # JWT — must be overridden via .env or environment variable in production
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # LLM API
    LLM_API_KEY: str = ""
    LLM_API_BASE: str = "https://api.openai.com/v1"
    LLM_MODEL: str = "gpt-4o-mini"

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

# Auto-generate a secure SECRET_KEY if not explicitly configured
if not settings.SECRET_KEY:
    settings.SECRET_KEY = secrets.token_urlsafe(48)
