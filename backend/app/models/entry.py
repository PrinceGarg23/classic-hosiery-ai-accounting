"""Ledger entry models — one sale/purchase bill and its lines.

Price and GST rate are snapshotted onto each line so historical bills never
change when item master data is edited later.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import EntryType, PaymentStatus
from app.core.database import Base
from app.models.base import TimestampMixin


class LedgerEntry(Base, TimestampMixin):
    """A single sale or purchase bill with GST breakup."""

    __tablename__ = "ledger_entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    entry_type: Mapped[EntryType] = mapped_column(
        Enum(EntryType, native_enum=False, length=20), index=True
    )
    party_id: Mapped[int] = mapped_column(ForeignKey("parties.id"), index=True)
    entry_date: Mapped[date] = mapped_column(Date, index=True)
    invoice_number: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)

    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    cgst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    sgst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    igst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    amount_paid: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)

    party: Mapped["Party"] = relationship(back_populates="entries")  # noqa: F821
    lines: Mapped[list["EntryLine"]] = relationship(
        back_populates="entry", cascade="all, delete-orphan"
    )
    payments: Mapped[list["Payment"]] = relationship(  # noqa: F821
        back_populates="entry", cascade="all, delete-orphan"
    )

    @property
    def balance_due(self) -> Decimal:
        """Amount still outstanding on this bill."""
        return self.total_amount - self.amount_paid

    @property
    def status(self) -> PaymentStatus:
        """Payment status derived from paid vs total (never stored)."""
        if self.amount_paid >= self.total_amount:
            return PaymentStatus.PAID
        if self.amount_paid > 0:
            return PaymentStatus.PARTIAL
        return PaymentStatus.UNPAID

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<LedgerEntry id={self.id} type={self.entry_type} total={self.total_amount}>"


class EntryLine(Base):
    """One line of a bill: item, quantity, snapshotted price and GST rate."""

    __tablename__ = "entry_lines"

    id: Mapped[int] = mapped_column(primary_key=True)
    entry_id: Mapped[int] = mapped_column(ForeignKey("ledger_entries.id"), index=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), index=True)
    quantity: Mapped[int]
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    gst_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))  # taxable value

    entry: Mapped[LedgerEntry] = relationship(back_populates="lines")
    item: Mapped["Item"] = relationship(back_populates="entry_lines")  # noqa: F821
