"""Business settings: DB profile with environment defaults on first use."""

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.constants import SETTINGS_SINGLETON_ID, AuditAction, AuditEntity
from app.models.settings import BusinessSettings
from app.models.user import User
from app.repositories.settings_repository import SettingsRepository
from app.schemas.settings import SettingsUpdate
from app.services.audit_service import record_audit


class SettingsService:
    """Read/update the singleton business profile."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings_repo = SettingsRepository(db)
        self.env = get_settings()

    def peek(self) -> BusinessSettings | None:
        """Existing profile without creating one (invoice/GST hot paths)."""
        return self.settings_repo.get_singleton()

    def get_or_create(self) -> BusinessSettings:
        """Profile row, initialised from environment defaults if absent."""
        row = self.peek()
        if row is None:
            row = BusinessSettings(
                id=SETTINGS_SINGLETON_ID,
                business_name=self.env.business_name,
                gstin=self.env.business_gstin,
                address=self.env.business_address,
                phone=None,
                email=None,
                state_code=self.env.business_state_code,
                demo_mode=True,
            )
            self.db.add(row)
            self.db.commit()
            self.db.refresh(row)
        return row

    def business_state_code(self) -> str:
        """State code for GST split: DB profile wins, env is the fallback."""
        row = self.peek()
        return row.state_code if row else self.env.business_state_code

    def update(self, payload: SettingsUpdate, actor: User | None = None) -> BusinessSettings:
        """Apply an admin profile update and audit it."""
        row = self.get_or_create()
        changes = payload.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(row, field, value)
        record_audit(
            self.db,
            actor,
            AuditAction.UPDATED,
            AuditEntity.SETTINGS,
            row.id,
            f"Business settings updated ({', '.join(sorted(changes)) or 'no changes'})",
        )
        self.db.commit()
        self.db.refresh(row)
        return row
