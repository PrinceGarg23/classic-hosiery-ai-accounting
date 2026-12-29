"""Inventory-plus endpoints: purchase orders, notes, product labels."""

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user, get_inventory_service
from app.core.constants import NoteType, PurchaseOrderStatus
from app.models.user import User
from app.schemas.common import Pagination
from app.schemas.inventory import (
    GoodsReceiptCreate,
    GoodsReceiptResult,
    NoteCreate,
    NoteRead,
    ProductLabel,
    PurchaseOrderCreate,
    PurchaseOrderRead,
)
from app.services.inventory_service import InventoryService

router = APIRouter()


@router.post(
    "/purchase-orders",
    response_model=PurchaseOrderRead,
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_order(
    payload: PurchaseOrderCreate,
    user: User = Depends(get_current_user),
    service: InventoryService = Depends(get_inventory_service),
) -> PurchaseOrderRead:
    """Create a purchase order to a supplier."""
    return service.create_purchase_order(payload, actor=user)  # type: ignore[return-value]


@router.get("/purchase-orders", response_model=list[PurchaseOrderRead])
def list_purchase_orders(
    status_filter: PurchaseOrderStatus | None = Query(default=None, alias="status"),
    pagination: Pagination = Depends(),
    service: InventoryService = Depends(get_inventory_service),
) -> list[PurchaseOrderRead]:
    """List purchase orders, optionally filtered by status."""
    return service.list_purchase_orders(  # type: ignore[return-value]
        status_filter, pagination.skip, pagination.limit
    )


@router.post("/purchase-orders/{order_id}/receive", response_model=GoodsReceiptResult)
def receive_goods(
    order_id: int,
    payload: GoodsReceiptCreate,
    user: User = Depends(get_current_user),
    service: InventoryService = Depends(get_inventory_service),
) -> GoodsReceiptResult:
    """Receive goods and convert them into a purchase bill."""
    return service.receive_goods(order_id, payload, actor=user)


@router.post("/purchase-orders/{order_id}/cancel", response_model=PurchaseOrderRead)
def cancel_purchase_order(
    order_id: int,
    user: User = Depends(get_current_user),
    service: InventoryService = Depends(get_inventory_service),
) -> PurchaseOrderRead:
    """Cancel a purchase order with no goods received."""
    return service.cancel_purchase_order(order_id, actor=user)  # type: ignore[return-value]


@router.post("/notes", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def create_note(
    payload: NoteCreate,
    user: User = Depends(get_current_user),
    service: InventoryService = Depends(get_inventory_service),
) -> NoteRead:
    """Create a credit note (sales return) or debit note (purchase return)."""
    return service.create_note(payload, actor=user)  # type: ignore[return-value]


@router.get("/notes", response_model=list[NoteRead])
def list_notes(
    note_type: NoteType | None = None,
    pagination: Pagination = Depends(),
    service: InventoryService = Depends(get_inventory_service),
) -> list[NoteRead]:
    """List credit/debit notes, newest first."""
    return service.list_notes(note_type, pagination.skip, pagination.limit)  # type: ignore[return-value]


@router.get("/product-labels", response_model=list[ProductLabel])
def product_labels(
    item_ids: str | None = Query(default=None, description="Comma-separated item ids"),
    service: InventoryService = Depends(get_inventory_service),
) -> list[ProductLabel]:
    """Barcode/SKU label data for the printable label sheet."""
    ids = [int(part) for part in item_ids.split(",") if part.strip()] if item_ids else None
    return service.product_labels(ids)
