"""
Application configuration via Pydantic BaseSettings.
All settings can be overridden with environment variables or a .env file.
"""

import json
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """InvoiceReconciler application settings."""

    DATABASE_URL: str = "sqlite+aiosqlite:///./invoice_reconciler.db"
    SECRET_KEY: str = "change-me-in-production"
    UPLOAD_DIR: str = "./uploads"
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]
    DEV_MODE: bool = True

    # Reconciliation defaults
    DEFAULT_AMOUNT_TOLERANCE: float = 0.01
    DEFAULT_DATE_TOLERANCE_DAYS: int = 5

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


settings = Settings()
