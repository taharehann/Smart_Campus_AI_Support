"""
Configuration settings for the CampusAI backend application.
Loads environment variables using Pydantic Settings with safe defaults.
"""

from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

_APP_DIR = Path(__file__).resolve().parent.parent  # backend/app


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables and .env file.
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    APP_ENV: str = "development"
    APP_NAME: str = "Smart Campus AI Decision Support and Automation System"
    API_V1_PREFIX: str = "/api"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    DATA_DIR: str = str(_APP_DIR / "data")
    ANN_MODEL_DIR: str = str(_APP_DIR / "data" / "ann")
    RANDOM_SEED: int = 42
    CSP_MAX_STEPS: int = 100000
    HISTORY_SNAPSHOT: str = str(_APP_DIR / "data" / "history.json")
    BOOKING_SNAPSHOT: str = str(_APP_DIR / "data" / "bookings.json")

    @property
    def cors_origin_list(self) -> List[str]:
        """
        Purpose : Convert comma-separated CORS_ORIGINS string into a list of origins.
        Inputs  : None (uses self.CORS_ORIGINS).
        Returns : List of allowed origin URLs as strings.
        Raises  : None.
        """
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
