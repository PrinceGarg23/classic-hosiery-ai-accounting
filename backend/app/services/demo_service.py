"""Demo-data reset (admin, demo mode only).

Clears business data (bills, parties, products, adjustments) and reloads
the fictional seed. Users, settings and the audit trail are preserved.
Refuses to run when demo mode is off, so real shop data cannot be wiped
by this action.
"""

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.core.constants import AuditAction, AuditEntity
from app.core.exceptions import ConflictError
from app.models.entry import EntryLine, LedgerEntry
from app.models.expense import Expense
from app.models.item import Item
from app.models.party import Party
from app.models.payment import Payment
from app.models.stock_adjustment import StockAdjustment
from app.models.user import User
from app.schemas.settings import DemoResetResult
from app.services.audit_service import record_audit
from app.services.settings_service import SettingsService


class DemoService:
    """Reset-and-reseed for demonstrations and training."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def reset_demo_data(self, actor: User) -> DemoResetResult:
        """Wipe demo business data and reload the seed (demo mode only)."""
        profile = SettingsService(self.db).get_or_create()
        if not profile.demo_mode:
            raise ConflictError(
                "Demo reset is disabled because demo mode is off. "
                "Turn demo mode on in Settings first if this is not real data."
            )
        for model in (Payment, Expense, EntryLine, LedgerEntry, StockAdjustment, Item, Party):
            self.db.execute(delete(model))
        record_audit(
            self.db,
            actor,
            AuditAction.DEMO_RESET,
            AuditEntity.SETTINGS,
            profile.id,
            "Demo data reset requested; business data cleared for reseed",
        )
        self.db.commit()
        self.db.expire_all()

        from app.seed import seed_demo_data  # local import: seed uses services

        counts = seed_demo_data(self.db, actor=actor)
        return DemoResetResult(
            message="Demo data has been reset to the sample dataset.",
            parties=counts["parties"],
            items=counts["items"],
            entries=counts["entries"],
        )
