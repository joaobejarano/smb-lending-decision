import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./app.db")
    webhook_secret: str = os.getenv("WEBHOOK_SECRET", "dev-secret-change-me")
    webhook_max_age_seconds: int = int(os.getenv("WEBHOOK_MAX_AGE_SECONDS", "300"))


settings = Settings()
