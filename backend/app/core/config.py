import os
from typing import Literal
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "MindHarbor"
    ENVIRONMENT: str = "development"
    DATABASE_URL: str
    TEST_DATABASE_URL: str = ""
    FRONTEND_URL: str = "http://localhost:5173"

    # Gemini AI Configuration
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # JWT Authentication (no default: app must fail at startup if missing or too short)
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    REFRESH_GRACE_SECONDS: int = 10

    # Refresh-token cookie settings (prod cross-site Vercel <-> Render needs secure=True, samesite="none")
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"

    # Crisis & Safety Contact Information
    TELE_MANAS_HELPLINE: str = "14416"
    KIRAN_HELPLINE: str = "1800-599-0019"
    EMERGENCY_IN: str = "112"
    CRISIS_US: str = "988"

    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret_key(cls, value: str) -> str:
        if not value or len(value.strip()) < 32:
            raise ValueError(
                "JWT_SECRET_KEY must be set and at least 32 characters long. "
                'Generate one with: python -c "import secrets; print(secrets.token_urlsafe(48))"'
            )
        return value

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        extra="ignore",
    )


settings = Settings()
