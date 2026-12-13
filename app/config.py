
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ENVIRONMENT: str = "development"

    SECRET_KEY: str = Field(min_length=32)

    BRS_API_KEY: str
    BRS_API_BASE_URL: str = "https://api.brsapi.ir"
    BRS_REQUEST_INTERVAL: float = 0.3
    BRS_TIMEOUT: float = 30.0

    DATABASE_URL: str = "sqlite:///./admin.db"

    SESSION_MAX_AGE: int = 60 * 60 * 8

    SESSION_HTTPS_ONLY: bool = False

    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
