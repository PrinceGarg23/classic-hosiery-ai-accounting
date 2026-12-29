"""Audit log response schema."""

from datetime import datetime

from app.core.constants import AuditAction, AuditEntity
from app.schemas.common import ORMModel


class AuditLogRead(ORMModel):
    """One audit-trail entry as returned to administrators."""

    id: int
    user_id: int | None
    user_email: str
    action: AuditAction
    entity_type: AuditEntity
    entity_id: int | None
    summary: str
    details: str | None
    created_at: datetime
