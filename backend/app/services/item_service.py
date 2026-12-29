"""Item business rules."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.item import Item
from app.repositories.item_repository import ItemRepository
from app.schemas.item import ItemCreate, ItemUpdate


class ItemService:
    """Create/read/update/delete items with SKU uniqueness enforced.

    Note: stock quantity is set at creation (opening stock) and afterwards
    changes only through ledger entries — see ``EntryService``.
    """

    def __init__(self, db: Session) -> None:
        self.db = db
        self.items = ItemRepository(db)

    def create_item(self, payload: ItemCreate) -> Item:
        """Create an item; duplicate SKU is a conflict."""
        if self.items.get_by_sku(payload.sku):
            raise ConflictError(f"An item with SKU {payload.sku} already exists")
        item = self.items.add(Item(**payload.model_dump()))
        self.db.commit()
        self.db.refresh(item)
        return item

    def get_item(self, item_id: int) -> Item:
        """Fetch one item or raise ``NotFoundError``."""
        item = self.items.get_by_id(item_id)
        if item is None:
            raise NotFoundError(f"Item {item_id} not found")
        return item

    def list_items(self, category: str | None, skip: int, limit: int) -> list[Item]:
        """List items, optionally filtered by category."""
        if category:
            return self.items.list_by_category(category, skip, limit)
        return self.items.list(skip, limit)

    def low_stock_items(self, threshold: int) -> list[Item]:
        """Items at or below the stock threshold."""
        return self.items.low_stock(threshold)

    def update_item(self, item_id: int, payload: ItemUpdate) -> Item:
        """Apply a partial update (stock quantity excluded by schema)."""
        item = self.get_item(item_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(item, field, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete_item(self, item_id: int) -> None:
        """Delete an item."""
        item = self.get_item(item_id)
        self.items.delete(item)
        self.db.commit()
