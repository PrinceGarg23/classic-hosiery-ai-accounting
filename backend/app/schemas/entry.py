"""Ledger entry request/response schemas."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.core.constants import EntryType, PaymentMode, PaymentStatus
from app.schemas.common import ORMModel


class EntryLineCreate(BaseModel):
    """One line of a bill being created."""

    item_id: int
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(ge=0)


class EntryCreate(BaseModel):
    """Payload for creating a sale/purchase bill."""

    entry_type: EntryType
    party_id: int
    entry_date: date
    invoice_number: str | None = Field(default=None, max_length=64)
    amount_paid: Decimal = Field(default=Decimal("0.00"), ge=0)
    payment_mode: PaymentMode = PaymentMode.CASH
    payment_date: date | None = None
    payment_reference: str | None = Field(default=None, max_length=100)
    notes: str | None = Field(default=None, max_length=500)
    lines: list[EntryLineCreate] = Field(min_length=1)


class EntryUpdate(BaseModel):
    """Safe edits only: invoice number / notes. Amounts and lines are
    immutable so GST and stock always reconcile — delete + recreate
    the bill to change them."""

    invoice_number: str | None = Field(default=None, max_length=64)
    notes: str | None = Field(default=None, max_length=500)


class PaymentCreate(BaseModel):
    """Payload for recording a payment against an existing bill."""

    amount: Decimal = Field(gt=0)
    mode: PaymentMode = PaymentMode.CASH
    payment_date: date | None = None
    reference: str | None = Field(default=None, max_length=100)
    notes: str | None = Field(default=None, max_length=500)


class EntryLineRead(ORMModel):
    """Bill line as returned by the API."""

    id: int
    item_id: int
    quantity: int
    unit_price: Decimal
    gst_rate: Decimal
    line_total: Decimal


class EntryRead(ORMModel):
    """Bill as returned by the API, including GST breakup and status."""

    id: int
    entry_type: EntryType
    party_id: int
    entry_date: date
    invoice_number: str | None
    subtotal: Decimal
    cgst_amount: Decimal
    sgst_amount: Decimal
    igst_amount: Decimal
    total_amount: Decimal
    amount_paid: Decimal
    balance_due: Decimal
    status: PaymentStatus
    notes: str | None
    lines: list[EntryLineRead]


class InvoiceShare(BaseModel):
    """WhatsApp share payload: wa.me link + message (PDF attached manually)."""

    whatsapp_url: str
    message: str
    party_phone: str | None
    note: str
