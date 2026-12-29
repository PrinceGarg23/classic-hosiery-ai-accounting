"""Item request/response schemas."""

from decimal import Decimal

from pydantic import BaseModel, Field

from app.core.constants import (
    DEFAULT_GST_RATE,
    DEFAULT_LOW_STOCK_THRESHOLD,
    DEFAULT_UNIT,
    GST_RATE_MAX,
    GST_RATE_MIN,
)
from app.schemas.common import ORMModel


class ItemBase(BaseModel):
    """Fields shared by create/update payloads."""

    sku: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    hsn_code: str = Field(min_length=4, max_length=8)
    gst_rate: Decimal = Field(default=DEFAULT_GST_RATE, ge=GST_RATE_MIN, le=GST_RATE_MAX)
    unit: str = Field(default=DEFAULT_UNIT, max_length=32)
    purchase_price: Decimal = Field(default=Decimal("0.00"), ge=0)
    sale_price: Decimal = Field(default=Decimal("0.00"), ge=0)
    stock_quantity: int = Field(default=0, ge=0)
    reorder_level: int = Field(default=DEFAULT_LOW_STOCK_THRESHOLD, ge=0)


class ItemCreate(ItemBase):
    """Payload for creating an item."""


class ItemUpdate(BaseModel):
    """Partial update payload; stock is intentionally not editable here.

    Stock changes only through ledger entries so it always reconciles.
    """

    name: str | None = Field(default=None, min_length=1, max_length=200)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    hsn_code: str | None = Field(default=None, min_length=4, max_length=8)
    gst_rate: Decimal | None = Field(default=None, ge=GST_RATE_MIN, le=GST_RATE_MAX)
    unit: str | None = Field(default=None, max_length=32)
    purchase_price: Decimal | None = Field(default=None, ge=0)
    sale_price: Decimal | None = Field(default=None, ge=0)
    reorder_level: int | None = Field(default=None, ge=0)


class ItemRead(ORMModel, ItemBase):
    """Item as returned by the API."""

    id: int
    stock_value: Decimal
