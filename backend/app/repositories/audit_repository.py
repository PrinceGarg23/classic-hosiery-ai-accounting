"""Audit log queries (newest first, filterable)."""

from sqlalchemy import select

from app.core.constants import AuditAction, AuditEntity
from app.models.audit import AuditLog
from app.repositories.base import BaseRepository


class AuditRepository(BaseRepository[AuditLog]):
    """Data access for the append-only audit trail."""

    model = AuditLog

    def list_filtered(
        self,
        skip: int,
        limit: int,
        entity_type: AuditEntity | None = None,
        action: AuditAction | None = None,
        entity_id: int | None = None,
    ) -> list[AuditLog]:
        """Filtered audit entries, newest first."""
        stmt = select(AuditLog)
        if entity_type is not None:
            stmt = stmt.where(AuditLog.entity_type == entity_type)
        if action is not None:
            stmt = stmt.where(AuditLog.action == action)
        if entity_id is not None:
            stmt = stmt.where(AuditLog.entity_id == entity_id)
        stmt = stmt.order_by(AuditLog.id.desc()).offset(skip).limit(limit)
        return list(self.db.scalars(stmt))
