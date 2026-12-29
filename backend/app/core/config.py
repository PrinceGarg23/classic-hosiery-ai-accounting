"""Application settings, loaded from environment variables.

Defaults are safe for local development. Production overrides via ``.env``
or the hosting platform's environment — secrets never live in code.
"""

from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.constants import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    BRAND_NAME,
    DEFAULT_BUSINESS_STATE_CODE,
    DEFAULT_LLM_BASE_URL,
    DEFAULT_LLM_MODEL,
    DEFAULT_LOGIN_RATE_LIMIT_ATTEMPTS,
    DEFAULT_LOGIN_RATE_LIMIT_WINDOW_SECONDS,
    DEMO_BUSINESS_ADDRESS,
    DEMO_BUSINESS_GSTIN,
    JWT_ALGORITHM,
    LLM_PROVIDER_RULE_BASED,
)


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

    # Auth: override JWT_SECRET in production (.env / hosting env).
    jwt_secret: str = "dev-only-change-me-in-production"
    jwt_algorithm: str = JWT_ALGORITHM
    access_token_expire_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES

    # Assistant LLM (optional). No key -> rule-based fallback, no network.
    llm_provider: str = LLM_PROVIDER_RULE_BASED
    llm_api_key: str = ""
    llm_model: str = DEFAULT_LLM_MODEL
    llm_base_url: str = DEFAULT_LLM_BASE_URL

    # Invoice header (dummy defaults; real values only via .env).
    business_name: str = BRAND_NAME
    business_gstin: str = DEMO_BUSINESS_GSTIN
    business_address: str = DEMO_BUSINESS_ADDRESS

    # Comma-separated allowed frontend origins.
    cors_origins: str = "http://localhost:5173"

    # Login abuse protection (per client IP, in-memory sliding window).
    login_rate_limit_attempts: int = DEFAULT_LOGIN_RATE_LIMIT_ATTEMPTS
    login_rate_limit_window_seconds: int = DEFAULT_LOGIN_RATE_LIMIT_WINDOW_SECONDS

    @field_validator("database_url", mode="before")
    @classmethod
    def _normalise_database_url(cls, value: object) -> object:
        """Accept Neon/Render style URLs; pin the installed psycopg driver."""
        if isinstance(value, str):
            for prefix in ("postgresql://", "postgres://"):
                if value.startswith(prefix):
                    return "postgresql+psycopg://" + value[len(prefix) :]
        return value

    @property
    def is_production(self) -> bool:
        """True when running with APP_ENV=production."""
        return self.app_env.strip().lower() == "production"

    @property
    def cors_origin_list(self) -> list[str]:
        """Parsed CORS origins."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings (one instance per process)."""
    return Settings()
