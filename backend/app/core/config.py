"""Application settings, loaded from environment variables.

Defaults are safe for local development. Production overrides via ``.env``
or the hosting platform's environment — secrets never live in code.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.constants import DEFAULT_BUSINESS_STATE_CODE


class Settings(BaseSettings):
    """Runtime configuration for the backend."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Classic Hosiery AI Accounting Assistant"
    app_env: str = "development"
    debug: bool = True

    # SQLite default for zero-setup local dev; PostgreSQL in production.
    database_url: str = "sqlite:///./classic_hosiery.db"

    # Two-digit GST state code of the business; drives CGST/SGST vs IGST.
    business_state_code: str = DEFAULT_BUSINESS_STATE_CODE

    # Comma-separated allowed frontend origins.
    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        """Parsed CORS origins."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings (one instance per process)."""
    return Settings()
