"""Payment ledger queries."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.core.constants import PaymentDirection, PaymentMode
from app.models.payment import Payment
from app.repositories.base import BaseRepository


class PaymentRepository(BaseRepository[Payment]):
    """Payment persistence and filtered ledger listing."""

    model = Payment

    def list_payments(
        self,
        skip: int,
        limit: int,
        party_id: int | None = None,
        direction: PaymentDirection | None = None,
        mode: PaymentMode | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[Payment]:
        """Payments newest first with party/entry loaded for display."""
        stmt = select(Payment).options(joinedload(Payment.party), joinedload(Payment.entry))
        if party_id is not None:
            stmt = stmt.where(Payment.party_id == party_id)
        if direction is not None:
            stmt = stmt.where(Payment.direction == direction)
        if mode is not None:
            stmt = stmt.where(Payment.mode == mode)
        if date_from is not None:
            stmt = stmt.where(Payment.payment_date >= date_from)
        if date_to is not None:
            stmt = stmt.where(Payment.payment_date <= date_to)
        stmt = (
            stmt.order_by(Payment.payment_date.desc(), Payment.id.desc()).offset(skip).limit(limit)
        )
        return list(self.db.scalars(stmt).unique())
