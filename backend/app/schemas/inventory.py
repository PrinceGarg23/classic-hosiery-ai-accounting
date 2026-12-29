"""Schemas for purchase orders, credit/debit notes, labels, daily closing."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.core.constants import NoteType, PurchaseOrderStatus
from app.schemas.common import ORMModel


class PurchaseOrderLineCreate(BaseModel):
    """One product line on a purchase order."""

    item_id: int
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(ge=0)


class PurchaseOrderCreate(BaseModel):
    """Payload for creating a purchase order to a supplier."""

    party_id: int
    order_date: date
    expected_date: date | None = None
    reference: str | None = Field(default=None, max_length=64)
    notes: str | None = Field(default=None, max_length=500)
    lines: list[PurchaseOrderLineCreate] = Field(min_length=1)


class PurchaseOrderLineRead(ORMModel):
    """Purchase order line with receipt progress."""

    id: int
    item_id: int
    quantity_ordered: int
    quantity_received: int
    quantity_pending: int
    unit_price: Decimal
    line_total: Decimal


class PurchaseOrderRead(ORMModel):
    """Purchase order as returned by the API."""

    id: int
    party_id: int
    order_date: date
    expected_date: date | None
    status: PurchaseOrderStatus
    reference: str | None
    notes: str | None
    total_amount: Decimal
    lines: list[PurchaseOrderLineRead]


class GoodsReceiptLine(BaseModel):
    """Quantity received now for one purchase order line."""

    line_id: int
    quantity: int = Field(gt=0)


class GoodsReceiptCreate(BaseModel):
    """Payload converting received goods into a purchase bill."""

    receipt_date: date
    invoice_number: str | None = Field(default=None, max_length=64)
    amount_paid: Decimal = Field(default=Decimal("0.00"), ge=0)
    lines: list[GoodsReceiptLine] = Field(min_length=1)


class GoodsReceiptResult(BaseModel):
    """Result of a goods receipt: updated order + created purchase bill id."""

    purchase_order: PurchaseOrderRead
    entry_id: int


class NoteLineCreate(BaseModel):
    """One returned product; price defaults to the original bill price."""

    item_id: int
    quantity: int = Field(gt=0)
    unit_price: Decimal | None = Field(default=None, ge=0)


class NoteCreate(BaseModel):
    """Payload for a credit note (sales return) or debit note (purchase return)."""

    note_type: NoteType
    entry_id: int
    note_date: date
    note_number: str | None = Field(default=None, max_length=64)
    reason: str | None = Field(default=None, max_length=500)
    lines: list[NoteLineCreate] = Field(min_length=1)


class NoteLineRead(ORMModel):
    """Note line as returned by the API."""

    id: int
    item_id: int
    quantity: int
    unit_price: Decimal
    gst_rate: Decimal
    line_total: Decimal


class NoteRead(ORMModel):
    """Credit/debit note with GST breakup."""

    id: int
    note_type: NoteType
    entry_id: int
    party_id: int
    note_date: date
    note_number: str | None
    reason: str | None
    subtotal: Decimal
    cgst_amount: Decimal
    sgst_amount: Decimal
    igst_amount: Decimal
    total_amount: Decimal
    lines: list[NoteLineRead]


class ProductLabel(BaseModel):
    """Printable barcode/SKU label data for one product."""

    item_id: int
    sku: str
    name: str
    category: str
    sale_price: Decimal
    unit: str
    barcode_value: str


class CashModeSummary(BaseModel):
    """Money movement total for one payment mode."""

    mode: str
    money_in: Decimal
    money_out: Decimal
    net: Decimal


class DailyClosingReport(BaseModel):
    """End-of-day closing: bills, receipts, payments, expenses, cash."""

    closing_date: date
    sales_count: int
    sales_total: Decimal
    purchases_count: int
    purchases_total: Decimal
    receipts_total: Decimal
    payments_total: Decimal
    expenses_total: Decimal
    credit_notes_total: Decimal
    debit_notes_total: Decimal
    cash_in: Decimal
    cash_out: Decimal
    net_cash: Decimal
    by_mode: list[CashModeSummary]
