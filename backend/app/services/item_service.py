"""Item business rules, including audited stock adjustments."""

from sqlalchemy.orm import Session

from app.core.constants import AuditAction, AuditEntity
from app.core.exceptions import ConflictError, NotFoundError
from app.models.item import Item
from app.models.stock_adjustment import StockAdjustment
from app.models.user import User
from app.repositories.item_repository import ItemRepository
from app.repositories.stock_adjustment_repository import StockAdjustmentRepository
from app.schemas.item import ItemCreate, ItemUpdate
from app.schemas.stock import StockAdjustmentCreate
from app.services.audit_service import record_audit


class ItemService:
    """Create/read/update/delete items with SKU uniqueness enforced.

    Note: stock quantity is set at creation (opening stock) and afterwards
    changes only through ledger entries — see ``EntryService``.
    """

    def __init__(self, db: Session) -> None:
        self.db = db
        self.items = ItemRepository(db)
        self.adjustments = StockAdjustmentRepository(db)

    def create_item(self, payload: ItemCreate, actor: User | None = None) -> Item:
        """Create an item; duplicate SKU is a conflict."""
        if self.items.get_by_sku(payload.sku):
            raise ConflictError(f"An item with SKU {payload.sku} already exists")
        item = self.items.add(Item(**payload.model_dump()))
        record_audit(
            self.db,
            actor,
            AuditAction.CREATED,
            AuditEntity.ITEM,
            item.id,
            f"Product created: {item.name} ({item.sku})",
        )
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

    def update_item(self, item_id: int, payload: ItemUpdate, actor: User | None = None) -> Item:
        """Apply a partial update (stock quantity excluded by schema)."""
        item = self.get_item(item_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(item, field, value)
        record_audit(
            self.db,
            actor,
            AuditAction.UPDATED,
            AuditEntity.ITEM,
            item.id,
            f"Product updated: {item.name} ({item.sku})",
        )
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete_item(self, item_id: int, actor: User | None = None) -> None:
        """Delete an item."""
        item = self.get_item(item_id)
        record_audit(
            self.db,
            actor,
            AuditAction.DELETED,
            AuditEntity.ITEM,
            item.id,
            f"Product deleted: {item.name} ({item.sku})",
        )
        self.items.delete(item)
        self.db.commit()

    def adjust_stock(
        self, item_id: int, payload: StockAdjustmentCreate, actor: User | None = None
    ) -> StockAdjustment:
        """Apply a signed stock correction; stock can never go negative."""
        item = self.get_item(item_id)
        resulting = item.stock_quantity + payload.quantity_delta
        if resulting < 0:
            raise ConflictError(
                f"Adjustment would make stock negative for {item.name}: "
                f"have {item.stock_quantity}, delta {payload.quantity_delta}"
            )
        item.stock_quantity = resulting
        adjustment = self.adjustments.add(
            StockAdjustment(
                item_id=item.id,
                quantity_delta=payload.quantity_delta,
                resulting_stock=resulting,
                reason=payload.reason,
                notes=payload.notes,
                created_by_user_id=actor.id if actor else None,
            )
        )
        record_audit(
            self.db,
            actor,
            AuditAction.STOCK_ADJUSTMENT,
            AuditEntity.ITEM,
            item.id,
            f"Stock adjusted for {item.name} ({item.sku}): "
            f"{payload.quantity_delta:+d} -> {resulting} ({payload.reason.value})",
            details=payload.notes,
        )
        self.db.commit()
        self.db.refresh(adjustment)
        return adjustment

    def list_adjustments(self, item_id: int, skip: int, limit: int) -> list[StockAdjustment]:
        """Adjustment history for one item (404 if the item is missing)."""
        self.get_item(item_id)
        return self.adjustments.list_for_item(item_id, skip, limit)
