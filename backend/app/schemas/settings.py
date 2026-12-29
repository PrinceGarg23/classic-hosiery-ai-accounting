"""Business settings schemas (profile printed on invoices)."""

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import ORMModel
from app.utils.validation import is_valid_gstin, is_valid_state_code, normalise_gstin


class SettingsRead(ORMModel):
    """Business profile as returned by the API."""

    business_name: str
    gstin: str | None
    address: str | None
    phone: str | None
    email: str | None
    state_code: str
    demo_mode: bool


class SettingsUpdate(BaseModel):
    """Admin-only partial update of the business profile."""

    business_name: str | None = Field(default=None, min_length=1, max_length=200)
    gstin: str | None = None
    address: str | None = Field(default=None, max_length=500)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=320)
    state_code: str | None = None
    demo_mode: bool | None = None

    @field_validator("gstin")
    @classmethod
    def validate_gstin(cls, value: str | None) -> str | None:
        """GSTIN, when present, must match the standard format."""
        normalised = normalise_gstin(value)
        if normalised is not None and not is_valid_gstin(normalised):
            raise ValueError("Invalid GSTIN format (expected 15 characters)")
        return normalised

    @field_validator("state_code")
    @classmethod
    def validate_state_code(cls, value: str | None) -> str | None:
        """State code must be two digits (drives CGST/SGST vs IGST)."""
        if value is not None and not is_valid_state_code(value):
            raise ValueError("state_code must be a two-digit GST state code, e.g. '07'")
        return value


class DemoResetResult(BaseModel):
    """Outcome of an admin demo-data reset."""

    message: str
    parties: int
    items: int
    entries: int
