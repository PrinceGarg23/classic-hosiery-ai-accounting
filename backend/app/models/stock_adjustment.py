"""Stock adjustment model — manual corrections outside sale/purchase."""

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import AdjustmentReason
from app.core.database import Base
from app.models.base import TimestampMixin


class StockAdjustment(Base, TimestampMixin):
    """A signed stock correction (damage, count fix, opening, ...)."""

    __tablename__ = "stock_adjustments"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"), index=True)
    quantity_delta: Mapped[int]  # signed; never zero (schema-enforced)
    resulting_stock: Mapped[int]
    reason: Mapped[AdjustmentReason] = mapped_column(
        Enum(AdjustmentReason, native_enum=False, length=20), index=True
    )
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )

    item: Mapped["Item"] = relationship()  # noqa: F821
