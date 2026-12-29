"""Audit trail recording — called inside the caller's transaction.

``record`` only flushes; the owning service commits, so a change and its
audit entry always land together (or roll back together).
"""

from sqlalchemy.orm import Session

from app.core.constants import SYSTEM_ACTOR_EMAIL, AuditAction, AuditEntity
from app.models.audit import AuditLog
from app.models.user import User
from app.repositories.audit_repository import AuditRepository


def record_audit(
    db: Session,
    actor: User | None,
    action: AuditAction,
    entity_type: AuditEntity,
    entity_id: int | None,
    summary: str,
    details: str | None = None,
) -> AuditLog:
    """Append one audit entry for ``actor`` (None = system/seed)."""
    entry = AuditLog(
        user_id=actor.id if actor else None,
        user_email=actor.email if actor else SYSTEM_ACTOR_EMAIL,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        summary=summary[:500],
        details=details,
    )
    db.add(entry)
    db.flush()
    return entry


class AuditService:
    """Read side of the audit trail (administrators only at the route)."""

    def __init__(self, db: Session) -> None:
        self.audit = AuditRepository(db)

    def list_entries(
        self,
        skip: int,
        limit: int,
        entity_type: AuditEntity | None = None,
        action: AuditAction | None = None,
        entity_id: int | None = None,
    ) -> list[AuditLog]:
        """Filtered audit entries, newest first."""
        return self.audit.list_filtered(skip, limit, entity_type, action, entity_id)
