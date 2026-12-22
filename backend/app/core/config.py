import os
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
    
    # JWT Authentication
    JWT_SECRET_KEY: str = "mindharbor_super_secret_jwt_key_dev_2026_change_in_prod"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Crisis & Safety Contact Information
    TELE_MANAS_HELPLINE: str = "14416"
    KIRAN_HELPLINE: str = "1800-599-0019"
    EMERGENCY_IN: str = "112"
    CRISIS_US: str = "988"

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
        extra="ignore"
    )


settings = Settings()
