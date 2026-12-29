"""Item endpoints."""

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.deps import get_item_service
from app.core.constants import DEFAULT_LOW_STOCK_THRESHOLD
from app.schemas.common import Pagination
from app.schemas.item import ItemCreate, ItemRead, ItemUpdate
from app.services.item_service import ItemService

router = APIRouter()


@router.post("", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, service: ItemService = Depends(get_item_service)) -> ItemRead:
    """Create a stock item (SKU must be unique)."""
    return service.create_item(payload)  # type: ignore[return-value]


@router.get("", response_model=list[ItemRead])
def list_items(
    category: str | None = None,
    pagination: Pagination = Depends(),
    service: ItemService = Depends(get_item_service),
) -> list[ItemRead]:
    """List items, optionally filtered by category."""
    return service.list_items(category, pagination.skip, pagination.limit)  # type: ignore[return-value]


@router.get("/low-stock", response_model=list[ItemRead])
def low_stock_items(
    threshold: int = Query(DEFAULT_LOW_STOCK_THRESHOLD, ge=0),
    service: ItemService = Depends(get_item_service),
) -> list[ItemRead]:
    """Items whose stock is at or below the threshold."""
    return service.low_stock_items(threshold)  # type: ignore[return-value]


@router.get("/{item_id}", response_model=ItemRead)
def get_item(item_id: int, service: ItemService = Depends(get_item_service)) -> ItemRead:
    """Get one item by id."""
    return service.get_item(item_id)  # type: ignore[return-value]


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    service: ItemService = Depends(get_item_service),
) -> ItemRead:
    """Partially update an item (stock moves only via entries)."""
    return service.update_item(item_id, payload)  # type: ignore[return-value]


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, service: ItemService = Depends(get_item_service)) -> Response:
    """Delete an item."""
    service.delete_item(item_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
