from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "Sales Forecasting API"

    APP_VERSION: str = "2.0.0"

    APP_DESCRIPTION: str = (
        "Machine learning powered sales forecasting and business analytics API"
    )

    API_V1_PREFIX: str = "/api/v1"

    ENVIRONMENT: str = "development"

    DEBUG: bool = False

    DATABASE_URL: str = "sqlite:///./sales.db"

    DATABASE_ECHO: bool = False

    LOG_LEVEL: str = "INFO"

    BACKEND_BASE_URL: str = "http://127.0.0.1:8000"

    FORECAST_PERSISTENCE_ENABLED: bool = False

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
