# app/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "servIQ"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True

    DATABASE_URL: str

    SERVIQ_API_URL: str = "http://localhost:9000/api/v1/chat"
    SERVIQ_API_KEY: str = ""
    SERVIQ_TIMEOUT_SECONDS: float = 10.0
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRES_MINUTES: int = 60
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
