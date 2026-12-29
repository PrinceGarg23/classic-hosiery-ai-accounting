"""Party model — a customer, a supplier, or both."""

from decimal import Decimal

from sqlalchemy import Enum, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import PartyType
from app.core.database import Base
from app.models.base import TimestampMixin


class Party(Base, TimestampMixin):
    """A business party (customer/supplier) the shop trades with."""

    __tablename__ = "parties"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    party_type: Mapped[PartyType] = mapped_column(
        Enum(PartyType, native_enum=False, length=20), default=PartyType.CUSTOMER, index=True
    )
    gstin: Mapped[str | None] = mapped_column(String(15), unique=True, nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    # Two-digit GST state code; decides CGST+SGST (same state) vs IGST.
    state_code: Mapped[str] = mapped_column(String(2), default="07")
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    opening_balance: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))

    entries: Mapped[list["LedgerEntry"]] = relationship(back_populates="party")  # noqa: F821

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Party id={self.id} name={self.name!r} type={self.party_type}>"
