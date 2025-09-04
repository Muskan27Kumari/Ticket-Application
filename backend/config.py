from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    DATABASE_URL: str = "mongodb://localhost:27017/ticket_app"
    SECRET_KEY: str = "your-secret-key"  # Change in production
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # MinIO Configuration
    MINIO_ENDPOINT: str = "http://minio:9000"
    MINIO_REGION: str = "us-east-1"
    MINIO_BUCKET: str = "ticket-app"
    MINIO_ROOT_USER: str = "minioadmin"
    MINIO_ROOT_PASSWORD: str = "minioadmin"

settings = Settings()