"""
Application configuration and settings.
Loads from environment variables with sensible defaults.
"""
import os
from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/predict_db"
    
    # Redis/Caching
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    
    # API Keys
    API_FOOTBALL_KEY: Optional[str] = None
    BETFAIR_API_KEY: Optional[str] = None
    BETFAIR_SESSION_TOKEN: Optional[str] = None
    PINNACLE_API_KEY: Optional[str] = None
    
    # Security
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    JWT_SECRET_KEY: str = "your-jwt-secret-key"
    JWT_ALGORITHM: str = "HS256"
    TOKEN_EXPIRY_HOURS: int = 24
    
    # Application
    APP_NAME: str = "ValueBet Intelligence"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173", "http://localhost:8080"]
    
    # Betting Parameters
    DEFAULT_BANKROLL: float = 5000.0
    DEFAULT_KELLY_FRACTION: float = 0.25
    MIN_EDGE_THRESHOLD: float = 0.05
    MIN_CONFIDENCE: float = 0.05
    
    # Error Tracking
    SENTRY_DSN: Optional[str] = None
    
    # Email (Optional)
    SMTP_SERVER: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    
    # Firebase/Notifications
    FCM_SERVER_KEY: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
