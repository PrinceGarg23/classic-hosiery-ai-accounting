"""Party request/response schemas."""

from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.constants import DEFAULT_BUSINESS_STATE_CODE, PartyType
from app.schemas.common import ORMModel
from app.utils.validation import is_valid_gstin, is_valid_state_code, normalise_gstin


class PartyBase(BaseModel):
    """Fields shared by create/update payloads."""

    name: str = Field(min_length=1, max_length=200)
    party_type: PartyType = PartyType.CUSTOMER
    gstin: str | None = None
    phone: str | None = Field(default=None, max_length=20)
    city: str | None = Field(default=None, max_length=100)
    state_code: str = DEFAULT_BUSINESS_STATE_CODE
    address: str | None = Field(default=None, max_length=500)
    opening_balance: Decimal = Decimal("0.00")

    @field_validator("gstin")
    @classmethod
    def validate_gstin(cls, value: str | None) -> str | None:
        """GSTIN, when present, must match the standard format."""
        normalised = normalise_gstin(value)
        if normalised is not None and not is_valid_gstin(normalised):
            raise ValueError("Invalid GSTIN format (expected 15 characters, e.g. 07ABCDE1234F1Z5)")
        return normalised

    @field_validator("state_code")
    @classmethod
    def validate_state_code(cls, value: str) -> str:
        """State code must be two digits (drives CGST/SGST vs IGST)."""
        if not is_valid_state_code(value):
            raise ValueError("state_code must be a two-digit GST state code, e.g. '07'")
        return value


class PartyCreate(PartyBase):
    """Payload for creating a party."""


class PartyUpdate(BaseModel):
    """Partial update payload; omitted fields stay unchanged."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    party_type: PartyType | None = None
    gstin: str | None = None
    phone: str | None = Field(default=None, max_length=20)
    city: str | None = Field(default=None, max_length=100)
    state_code: str | None = None
    address: str | None = Field(default=None, max_length=500)
    opening_balance: Decimal | None = None

    _validate_gstin = field_validator("gstin")(PartyBase.validate_gstin.__func__)  # type: ignore[attr-defined]


class PartyRead(ORMModel, PartyBase):
    """Party as returned by the API."""

    id: int
