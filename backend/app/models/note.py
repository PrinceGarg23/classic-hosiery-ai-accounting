"""Credit/debit note models — sales and purchase returns against a bill."""

from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import NoteType
from app.core.database import Base
from app.models.base import TimestampMixin


class CreditDebitNote(Base, TimestampMixin):
    """A return note linked to its original bill, with GST reversal."""

    __tablename__ = "credit_debit_notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    note_type: Mapped[NoteType] = mapped_column(
        Enum(NoteType, native_enum=False, length=20), index=True
    )
    entry_id: Mapped[int] = mapped_column(ForeignKey("ledger_entries.id"), index=True)
    party_id: Mapped[int] = mapped_column(ForeignKey("parties.id"), index=True)
    note_date: Mapped[date] = mapped_column(Date, index=True)
    note_number: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    cgst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    sgst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    igst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )

    lines: Mapped[list["NoteLine"]] = relationship(
        back_populates="note", cascade="all, delete-orphan"
    )


class NoteLine(Base):
    """One returned product line at the original bill price."""

    __tablename__ = "note_lines"

    id: Mapped[int] = mapped_column(primary_key=True)
    note_id: Mapped[int] = mapped_column(ForeignKey("credit_debit_notes.id"), index=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), index=True)
    quantity: Mapped[int]
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    gst_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    note: Mapped[CreditDebitNote] = relationship(back_populates="lines")
    item: Mapped["Item"] = relationship()  # noqa: F821
