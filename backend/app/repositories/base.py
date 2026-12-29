"""Generic repository with common CRUD operations."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import Base


class BaseRepository[ModelT: Base]:
    """Common create/read/update/delete operations for one model."""

    model: type[ModelT]

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, entity_id: int) -> ModelT | None:
        """Fetch one row by primary key, or ``None``."""
        return self.db.get(self.model, entity_id)

    def list(self, skip: int = 0, limit: int = 50) -> list[ModelT]:
        """Fetch a page of rows ordered by id."""
        stmt = select(self.model).order_by(self.model.id).offset(skip).limit(limit)  # type: ignore[attr-defined]
        return list(self.db.scalars(stmt))

    def count(self) -> int:
        """Total row count."""
        return len(list(self.db.scalars(select(self.model.id))))  # type: ignore[attr-defined]

    def add(self, entity: ModelT) -> ModelT:
        """Insert a row and flush so its id is available."""
        self.db.add(entity)
        self.db.flush()
        return entity

    def delete(self, entity: ModelT) -> None:
        """Delete a row."""
        self.db.delete(entity)
        self.db.flush()
