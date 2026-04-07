"""Application configuration from environment variables."""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    DATABASE_URL: str
    REDIS_URL: str
    
    # API Keys
    OPENAI_API_KEY: str
    RAPIDAPI_KEY: str = "your-rapidapi-key-here"
    INVINCIBLE_OCEAN_CLIENT_ID: str = ""
    INVINCIBLE_OCEAN_SECRET_KEY: str = ""
    
    # Celery
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str
    USE_CELERY: bool = False
    
    # Application
    MAX_PHOTOS_PER_REPORT: int = 6
    REPORT_CACHE_TTL_SECONDS: int = 604800
    USE_MOCK_RTO: bool = True
    USE_MOCK_DAMAGE: bool = False
    PRICE_MODEL_PATH: str = "./ml/price_model.json"
    DAMAGE_MODEL_PATH: str = "./ml/damage_model/best.pt"
    
    # Security
    SECRET_KEY: str = "change-this-in-production"
    CORS_ORIGINS: str = "http://localhost:3000"
    
    # File Upload
    MAX_FILE_SIZE_MB: int = 10
    UPLOAD_DIR: str = "./uploads"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins into list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
