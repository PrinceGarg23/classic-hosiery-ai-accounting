"""FastAPI application factory.

Run locally: ``uvicorn app.main:app --reload`` (from the backend folder).
Interactive API docs: http://localhost:8000/docs
"""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.constants import API_V1_PREFIX, HEALTH_PATH
from app.core.database import init_db
from app.core.exceptions import DomainError
from app.core.logging import configure_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup/shutdown hooks."""
    settings = get_settings()
    configure_logging(settings.debug)
    init_db()
    logger.info("%s started (env=%s)", settings.app_name, settings.app_env)
    yield


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        description=(
            "Accounting assistant for a wholesale hosiery business: parties, "
            "items, GST billing entries, stock, dashboard and a "
            "natural-language query endpoint. Demo data only."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(DomainError)
    async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
        """Map domain exceptions to HTTP responses in one place."""
        return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})

    @app.get(HEALTH_PATH, tags=["health"])
    def health() -> dict[str, str]:
        """Root liveness probe (for hosting platforms)."""
        return {"status": "ok"}

    app.include_router(api_router, prefix=API_V1_PREFIX)
    return app


app = create_app()
