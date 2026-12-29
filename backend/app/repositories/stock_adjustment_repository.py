"""Stock adjustment queries."""

from sqlalchemy import select

from app.models.stock_adjustment import StockAdjustment
from app.repositories.base import BaseRepository


class StockAdjustmentRepository(BaseRepository[StockAdjustment]):
    """Adjustment history per item, newest first."""

    model = StockAdjustment

    def list_for_item(self, item_id: int, skip: int = 0, limit: int = 50) -> list[StockAdjustment]:
        """Adjustments recorded against one item."""
        stmt = (
            select(StockAdjustment)
            .where(StockAdjustment.item_id == item_id)
            .order_by(StockAdjustment.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(stmt))
