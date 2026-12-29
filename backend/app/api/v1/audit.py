"""Audit trail endpoint (administrators only)."""

from fastapi import APIRouter, Depends

from app.api.deps import get_audit_service, require_admin
from app.core.constants import AuditAction, AuditEntity
from app.models.user import User
from app.schemas.audit import AuditLogRead
from app.schemas.common import Pagination
from app.services.audit_service import AuditService

router = APIRouter()


@router.get("", response_model=list[AuditLogRead])
def list_audit_entries(
    entity_type: AuditEntity | None = None,
    action: AuditAction | None = None,
    entity_id: int | None = None,
    pagination: Pagination = Depends(),
    _admin: User = Depends(require_admin),
    service: AuditService = Depends(get_audit_service),
) -> list[AuditLogRead]:
    """Who created/edited/deleted what, newest first."""
    return service.list_entries(  # type: ignore[return-value]
        pagination.skip,
        pagination.limit,
        entity_type=entity_type,
        action=action,
        entity_id=entity_id,
    )
