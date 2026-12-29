"""Domain exceptions raised by the service layer.

Services never raise HTTP exceptions; the API layer maps these to status
codes in one place (``app/main.py``).
"""


class DomainError(Exception):
    """Base class for expected, user-facing domain errors."""

    status_code = 400


class NotFoundError(DomainError):
    """Requested resource does not exist."""

    status_code = 404


class ConflictError(DomainError):
    """Request conflicts with current state (duplicate SKU, low stock...)."""

    status_code = 409


class ValidationError(DomainError):
    """Request is well-formed but violates a business rule."""

    status_code = 422


class RateLimitError(DomainError):
    """Too many requests in the configured window."""

    status_code = 429


class ServiceUnavailableError(DomainError):
    """A required dependency (database) is unavailable."""

    status_code = 503
