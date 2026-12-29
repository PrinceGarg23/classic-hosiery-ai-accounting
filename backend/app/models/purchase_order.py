"""Purchase order models — order to supplier, goods receipt converts to bill."""

from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import PurchaseOrderStatus
from app.core.database import Base
from app.models.base import TimestampMixin


class PurchaseOrder(Base, TimestampMixin):
    """An order placed with a supplier; stock moves only on goods receipt."""

    __tablename__ = "purchase_orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    party_id: Mapped[int] = mapped_column(ForeignKey("parties.id"), index=True)
    order_date: Mapped[date] = mapped_column(Date, index=True)
    expected_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[PurchaseOrderStatus] = mapped_column(
        Enum(PurchaseOrderStatus, native_enum=False, length=30),
        default=PurchaseOrderStatus.ORDERED,
        index=True,
    )
    reference: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )

    party: Mapped["Party"] = relationship()  # noqa: F821
    lines: Mapped[list["PurchaseOrderLine"]] = relationship(
        back_populates="purchase_order", cascade="all, delete-orphan"
    )

    @property
    def total_amount(self) -> Decimal:
        """Ordered value excluding GST."""
        return sum((line.line_total for line in self.lines), Decimal("0.00"))


class PurchaseOrderLine(Base):
    """One ordered product with received quantity tracking."""

    __tablename__ = "purchase_order_lines"

    id: Mapped[int] = mapped_column(primary_key=True)
    purchase_order_id: Mapped[int] = mapped_column(ForeignKey("purchase_orders.id"), index=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), index=True)
    quantity_ordered: Mapped[int]
    quantity_received: Mapped[int] = mapped_column(default=0)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    purchase_order: Mapped[PurchaseOrder] = relationship(back_populates="lines")
    item: Mapped["Item"] = relationship()  # noqa: F821

    @property
    def quantity_pending(self) -> int:
        """Quantity still to arrive."""
        return self.quantity_ordered - self.quantity_received
