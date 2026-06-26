"""Application configuration"""
from typing import List
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

    # App
    APP_NAME: str = "VideoLink"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production-use-random-string"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://videolink:videolink@localhost:5432/videolink"

    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    CACHE_TTL: int = 3600  # 1 hour

    # Rate limiting
    RATE_LIMIT_REQUESTS: int = 20
    RATE_LIMIT_WINDOW: int = 60  # seconds

    # CORS - stored as comma-separated string in env
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:3001,https://videolink.app"

    # Playwright
    PLAYWRIGHT_TIMEOUT: int = 30000  # ms
    USE_PLAYWRIGHT: bool = True

    # Request settings
    REQUEST_TIMEOUT: int = 30
    MAX_URL_LENGTH: int = 2048

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]


settings = Settings()
