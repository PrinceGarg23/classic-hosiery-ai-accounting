"""Payment model — one receipt/payment movement against a bill.

``LedgerEntry.amount_paid`` stays the fast aggregate; every movement is
also recorded here so the payments ledger can filter by party, date and
mode, and party statements can show a dated running balance.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import PaymentDirection, PaymentMode
from app.core.database import Base
from app.models.base import TimestampMixin


class Payment(Base, TimestampMixin):
    """Money received from a customer or paid to a supplier for one bill."""

    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True)
    entry_id: Mapped[int] = mapped_column(ForeignKey("ledger_entries.id"), index=True)
    party_id: Mapped[int] = mapped_column(ForeignKey("parties.id"), index=True)
    direction: Mapped[PaymentDirection] = mapped_column(
        Enum(PaymentDirection, native_enum=False, length=20), index=True
    )
    payment_date: Mapped[date] = mapped_column(Date, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    mode: Mapped[PaymentMode] = mapped_column(
        Enum(PaymentMode, native_enum=False, length=30), default=PaymentMode.CASH, index=True
    )
    reference: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )

    entry: Mapped["LedgerEntry"] = relationship(back_populates="payments")  # noqa: F821
    party: Mapped["Party"] = relationship()  # noqa: F821

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Payment id={self.id} direction={self.direction} amount={self.amount}>"
