"""Payment ledger response schemas."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel

from app.core.constants import PaymentDirection, PaymentMode


class PaymentRead(BaseModel):
    """One receipt/payment movement with party and bill context."""

    id: int
    entry_id: int
    party_id: int
    party_name: str
    entry_type: str
    invoice_number: str | None
    direction: PaymentDirection
    payment_date: date
    amount: Decimal
    mode: PaymentMode
    reference: str | None
    notes: str | None


class PaymentLedger(BaseModel):
    """Filtered payments with money-in / money-out totals."""

    total_receipts: Decimal
    total_payments: Decimal
    net_movement: Decimal
    rows: list[PaymentRead]
