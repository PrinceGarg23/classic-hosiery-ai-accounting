"""Stock adjustment schemas."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.core.constants import AdjustmentReason
from app.schemas.common import ORMModel


class StockAdjustmentCreate(BaseModel):
    """Signed stock correction; zero is meaningless and rejected."""

    quantity_delta: int
    reason: AdjustmentReason = AdjustmentReason.COUNT_CORRECTION
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("quantity_delta")
    @classmethod
    def delta_not_zero(cls, value: int) -> int:
        """An adjustment must actually change stock."""
        if value == 0:
            raise ValueError("quantity_delta must not be zero")
        return value


class StockAdjustmentRead(ORMModel):
    """Recorded adjustment as returned by the API."""

    id: int
    item_id: int
    quantity_delta: int
    resulting_stock: int
    reason: AdjustmentReason
    notes: str | None
    created_by_user_id: int | None
    created_at: datetime
