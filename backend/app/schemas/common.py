"""Shared schema pieces: ORM base config and pagination parameters."""

from fastapi import Query
from pydantic import BaseModel, ConfigDict

from app.core.constants import DEFAULT_PAGE_LIMIT, DEFAULT_PAGE_SKIP, MAX_PAGE_LIMIT


class ORMModel(BaseModel):
    """Base for response schemas built from ORM objects."""

    model_config = ConfigDict(from_attributes=True)


class Pagination:
    """Reusable skip/limit query parameters for list endpoints."""

    def __init__(
        self,
        skip: int = Query(DEFAULT_PAGE_SKIP, ge=0),
        limit: int = Query(DEFAULT_PAGE_LIMIT, ge=1, le=MAX_PAGE_LIMIT),
    ) -> None:
        self.skip = skip
        self.limit = limit
