from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database
    DATABASE_URL: str = "postgresql://foodtrucks_user:foodtrucks_pass@db:5432/foodtrucks_db"
    POSTGRES_USER: str = "foodtrucks_user"
    POSTGRES_PASSWORD: str = "foodtrucks_pass"
    POSTGRES_DB: str = "foodtrucks_db"
    
    # API
    API_TITLE: str = "Food Trucks API"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "API for finding food trucks in San Francisco"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

