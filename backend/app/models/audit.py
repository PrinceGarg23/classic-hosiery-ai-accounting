"""Audit log model — who did what, when (append-only)."""

from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import AuditAction, AuditEntity
from app.core.database import Base
from app.models.base import TimestampMixin


class AuditLog(Base, TimestampMixin):
    """One recorded change. User email is snapshotted so history survives
    user deactivation or deletion."""

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    user_email: Mapped[str] = mapped_column(String(320), index=True)
    action: Mapped[AuditAction] = mapped_column(
        Enum(AuditAction, native_enum=False, length=20), index=True
    )
    entity_type: Mapped[AuditEntity] = mapped_column(
        Enum(AuditEntity, native_enum=False, length=20), index=True
    )
    entity_id: Mapped[int | None] = mapped_column(nullable=True, index=True)
    summary: Mapped[str] = mapped_column(String(500))
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
