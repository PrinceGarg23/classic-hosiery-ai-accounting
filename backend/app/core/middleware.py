"""Production middleware: request ids, security headers, login rate limit.

Pure ASGI middleware (no extra dependencies). The login limiter is an
in-memory sliding window per client IP — correct for the single-instance
deployment in the ship checklist; move it to Redis before scaling out.
"""

import logging
import time
import uuid
from collections import defaultdict, deque

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.constants import (
    HSTS_HEADER_VALUE,
    LOGIN_PATH_SUFFIX,
    REQUEST_ID_HEADER,
    SECURITY_HEADERS,
)
from app.core.logging import request_id_var

logger = logging.getLogger(__name__)


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Assign/propagate a request id, log timing, add security headers."""

    def __init__(self, app, *, production: bool = False) -> None:  # noqa: ANN001
        super().__init__(app)
        self.production = production

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = request.headers.get(REQUEST_ID_HEADER) or uuid.uuid4().hex[:16]
        token = request_id_var.set(request_id)
        started = time.perf_counter()
        try:
            response = await call_next(request)
        finally:
            request_id_var.reset(token)
        elapsed_ms = (time.perf_counter() - started) * 1000
        response.headers[REQUEST_ID_HEADER] = request_id
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if self.production:
            response.headers.setdefault("Strict-Transport-Security", HSTS_HEADER_VALUE)
        logger.info(
            "%s %s -> %s (%.1f ms)",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
        )
        return response


class LoginRateLimitMiddleware(BaseHTTPMiddleware):
    """Throttle credential-stuffing: N login attempts per IP per window."""

    def __init__(self, app, *, max_attempts: int, window_seconds: int) -> None:  # noqa: ANN001
        super().__init__(app)
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._attempts: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.method != "POST" or not request.url.path.endswith(LOGIN_PATH_SUFFIX):
            return await call_next(request)
        client_ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        bucket = self._attempts[client_ip]
        while bucket and now - bucket[0] > self.window_seconds:
            bucket.popleft()
        if len(bucket) >= self.max_attempts:
            retry_after = max(1, int(self.window_seconds - (now - bucket[0])))
            logger.warning("Login rate limit hit for %s", client_ip)
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many sign-in attempts. Please try again later."},
                headers={"Retry-After": str(retry_after)},
            )
        bucket.append(now)
        return await call_next(request)
