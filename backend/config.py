"""Application configuration from environment variables."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        # The repo-root .env is shared with docker compose; backend/.env overrides it.
        env_file=("../.env", ".env"),
        case_sensitive=True,
        extra="ignore",
    )

    # Database
    DATABASE_URL: str = "sqlite:///./clearcar.db"
    REDIS_URL: str = ""  # Optional: caches RTO lookups

    # API keys (all optional)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-6-luna"
    RAPIDAPI_KEY: str = ""
    INVINCIBLE_OCEAN_CLIENT_ID: str = ""
    INVINCIBLE_OCEAN_SECRET_KEY: str = ""

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    USE_CELERY: bool = False

    # Application
    MAX_PHOTOS_PER_REPORT: int = 6
    REPORT_CACHE_TTL_SECONDS: int = 604800
    RATE_LIMIT_PER_MINUTE: int = 10
    USE_MOCK_RTO: bool = False
    PRICE_MODEL_PATH: str = "./ml/price_model.joblib"
    DAMAGE_MODEL_PATH: str = "./ml/damage_model/best.pt"

    # Security
    CORS_ORIGINS: str = "http://localhost:3000"

    # File upload
    MAX_FILE_SIZE_MB: int = 10
    UPLOAD_DIR: str = "./uploads"

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins into list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


def is_configured(value: str) -> bool:
    """True when a credential is set to something other than a template placeholder."""
    return bool(value) and not value.startswith(("your-", "sk-your-"))


settings = Settings()
