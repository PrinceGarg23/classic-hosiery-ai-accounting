"""FastAPI application factory.

Run locally: ``uvicorn app.main:app --reload`` (from the backend folder).
Interactive API docs: http://localhost:8000/docs (disabled in production).
"""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.constants import (
    API_V1_PREFIX,
    APP_VERSION,
    CORS_ALLOW_HEADERS,
    CORS_ALLOW_METHODS,
    HEALTH_PATH,
    READINESS_PATH,
)
from app.core.database import SessionLocal, init_db
from app.core.exceptions import DomainError
from app.core.logging import configure_logging
from app.core.middleware import LoginRateLimitMiddleware, RequestContextMiddleware

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup/shutdown hooks."""
    settings = get_settings()
    configure_logging(settings.debug and not settings.is_production)
    init_db()
    if settings.is_production and settings.jwt_secret.startswith("dev-only"):
        logger.warning("JWT_SECRET is still the development default — set a real secret!")
    logger.info("%s started (env=%s)", settings.app_name, settings.app_env)
    yield


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    production = settings.is_production
    app = FastAPI(
        title=settings.app_name,
        description=(
            "Accounting assistant for a wholesale hosiery business: parties, "
            "items, GST billing entries, stock, dashboard and a "
            "natural-language query endpoint."
        ),
        version=APP_VERSION,
        lifespan=lifespan,
        docs_url=None if production else "/docs",
        redoc_url=None if production else "/redoc",
        openapi_url=None if production else "/openapi.json",
    )

    # Order matters: last added runs first. CORS outermost for preflight,
    # then request context/security headers, then the login limiter.
    app.add_middleware(
        LoginRateLimitMiddleware,
        max_attempts=settings.login_rate_limit_attempts,
        window_seconds=settings.login_rate_limit_window_seconds,
    )
    app.add_middleware(RequestContextMiddleware, production=production)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=CORS_ALLOW_METHODS,
        allow_headers=CORS_ALLOW_HEADERS,
    )

    @app.exception_handler(DomainError)
    async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
        """Map domain exceptions to HTTP responses in one place."""
        return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Return a clean, user-readable validation message."""
        first = exc.errors()[0] if exc.errors() else {}
        field = ".".join(str(part) for part in first.get("loc", [])[1:]) or "request"
        message = first.get("msg", "Invalid value")
        return JSONResponse(status_code=422, content={"detail": f"Invalid {field}: {message}"})

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        """Normalise framework HTTP errors to the same shape."""
        detail = exc.detail if isinstance(exc.detail, str) else "Request failed."
        return JSONResponse(
            status_code=exc.status_code, content={"detail": detail}, headers=exc.headers or {}
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
        """Never leak internals; log with the request id for tracing."""
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Something went wrong. Please try again."},
        )

    @app.get(HEALTH_PATH, tags=["health"])
    def health() -> dict[str, str]:
        """Liveness probe: the process is up (no dependency checks)."""
        return {"status": "ok", "version": APP_VERSION}

    @app.get(READINESS_PATH, tags=["health"])
    def readiness() -> JSONResponse:
        """Readiness probe: the database answers a trivial query."""
        try:
            with SessionLocal() as session:
                session.execute(text("SELECT 1"))
        except Exception:
            logger.exception("Readiness check failed: database unavailable")
            return JSONResponse(
                status_code=503, content={"status": "not_ready", "database": "unavailable"}
            )
        return JSONResponse(content={"status": "ready", "database": "ok"})

    app.include_router(api_router, prefix=API_V1_PREFIX)
    return app


app = create_app()
