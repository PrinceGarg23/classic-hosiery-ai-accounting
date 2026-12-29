"""Item model — a stock-keeping unit (socks, gloves, caps, ...)."""

from decimal import Decimal

from sqlalchemy import Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import DEFAULT_GST_RATE, DEFAULT_UNIT
from app.core.database import Base
from app.models.base import TimestampMixin


class Item(Base, TimestampMixin):
    """A sellable/stockable product with HSN code and GST rate."""

    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    category: Mapped[str] = mapped_column(String(100), index=True)
    hsn_code: Mapped[str] = mapped_column(String(8))
    gst_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=DEFAULT_GST_RATE)
    unit: Mapped[str] = mapped_column(String(32), default=DEFAULT_UNIT)
    purchase_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    sale_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    # Stock changes ONLY through ledger entries (sale -, purchase +).
    stock_quantity: Mapped[int] = mapped_column(default=0)

    entry_lines: Mapped[list["EntryLine"]] = relationship(back_populates="item")  # noqa: F821

    @property
    def stock_value(self) -> Decimal:
        """Inventory value at purchase price."""
        return self.purchase_price * self.stock_quantity

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Item id={self.id} sku={self.sku!r} stock={self.stock_quantity}>"
