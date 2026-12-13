"""Runtime configuration.

Every setting is read from environment variables only, as required by the
platform conventions (no secrets in code, no secrets in files).
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_prefix="", extra="ignore")

    app_env: str = "local"
    app_name: str = "membership-space-backend"
    database_url: str = ""
    redis_url: str = ""
    cov_min: int = 80


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide settings instance."""
    return Settings()
