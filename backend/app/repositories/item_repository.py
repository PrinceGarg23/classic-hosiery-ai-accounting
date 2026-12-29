"""Item queries, including stock aggregates."""

from decimal import Decimal

from sqlalchemy import func, select

from app.models.item import Item
from app.repositories.base import BaseRepository


class ItemRepository(BaseRepository[Item]):
    """Data access for items."""

    model = Item

    def get_by_sku(self, sku: str) -> Item | None:
        """Fetch an item by its unique SKU."""
        return self.db.scalar(select(Item).where(Item.sku == sku))

    def list_by_category(self, category: str, skip: int, limit: int) -> list[Item]:
        """List items in one category (socks, gloves, caps, ...)."""
        stmt = (
            select(Item)
            .where(Item.category == category)
            .order_by(Item.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(stmt))

    def low_stock(self, threshold: int) -> list[Item]:
        """Items whose stock is at or below ``threshold``, lowest first."""
        stmt = select(Item).where(Item.stock_quantity <= threshold).order_by(Item.stock_quantity)
        return list(self.db.scalars(stmt))

    def low_stock_alerts(self) -> list[Item]:
        """Items at/below their own reorder level, lowest stock first."""
        stmt = (
            select(Item)
            .where(Item.stock_quantity <= Item.reorder_level)
            .order_by(Item.stock_quantity)
        )
        return list(self.db.scalars(stmt))

    def total_stock_value(self) -> Decimal:
        """Inventory value at purchase price across all items."""
        value = self.db.scalar(
            select(func.coalesce(func.sum(Item.purchase_price * Item.stock_quantity), 0))
        )
        return Decimal(value or 0)
