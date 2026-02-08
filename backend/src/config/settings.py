"""
Environment configuration management for Todo Pro backend
"""

import os
from typing import Optional
from pydantic import BaseSettings, validator
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables or .env file
    """
    
    # Database settings
    DATABASE_URL: str = "postgresql://user:password@localhost/todo_db"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_POOL_TIMEOUT: int = 30
    
    # JWT settings
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Kafka settings
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    TASK_TOPIC: str = "task-events"
    
    # Dapr settings
    DAPR_HTTP_PORT: str = "3500"
    DAPR_GRPC_PORT: str = "50001"
    DAPR_APP_ID: str = "todo-backend"
    
    # Application settings
    APP_NAME: str = "Todo Pro Backend"
    DEBUG: bool = False
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Logging settings
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "app.log"
    
    # Redis settings (if needed)
    REDIS_URL: str = "redis://localhost:6379"
    
    # External service URLs
    FRONTEND_URL: str = "http://localhost:3000"
    
    # Validation
    @validator("DATABASE_POOL_SIZE")
    def validate_pool_size(cls, v):
        if v <= 0:
            raise ValueError("DATABASE_POOL_SIZE must be greater than 0")
        if v > 100:
            raise ValueError("DATABASE_POOL_SIZE should not exceed 100")
        return v
    
    @validator("ACCESS_TOKEN_EXPIRE_MINUTES")
    def validate_token_expiry(cls, v):
        if v <= 0:
            raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES must be greater than 0")
        if v > 1440:  # More than a day
            raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES should not exceed 1440 (1 day)")
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    Using lru_cache ensures that the settings are loaded only once
    """
    return Settings()


# Convenience function to get environment-specific config
def get_env_variable(var_name: str, default_value: Optional[str] = None) -> Optional[str]:
    """
    Get an environment variable with optional default value
    """
    return os.environ.get(var_name, default_value)


# Convenience function to check if running in specific environment
def is_production() -> bool:
    """
    Check if the application is running in production environment
    """
    return os.getenv("ENVIRONMENT", "").lower() == "production"


def is_development() -> bool:
    """
    Check if the application is running in development environment
    """
    return os.getenv("ENVIRONMENT", "").lower() == "development"


def is_testing() -> bool:
    """
    Check if the application is running in testing environment
    """
    return os.getenv("ENVIRONMENT", "").lower() == "testing"


# Export the settings instance
settings = get_settings()