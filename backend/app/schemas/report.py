"""Report response schemas: GST summary, receivables ageing, sales by item."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class GstSummaryRow(BaseModel):
    """One entry-type slice of a month's GST position."""

    entry_type: str
    bill_count: int
    taxable_value: Decimal
    cgst_amount: Decimal
    sgst_amount: Decimal
    igst_amount: Decimal
    total_tax: Decimal
    total_amount: Decimal


class GstSummary(BaseModel):
    """Monthly GST summary: output tax (sales) vs input tax (purchases).

    ``net_tax_payable`` = output tax - input tax credit; negative means
    excess input credit carried forward. Information only — filing figures
    must still be reconciled by the accountant (GSTR-1/3B).
    """

    year: int
    month: int
    sales: GstSummaryRow
    purchases: GstSummaryRow
    net_tax_payable: Decimal


class AgeingBucket(BaseModel):
    """Outstanding balance inside one age band."""

    label: str
    amount: Decimal
    bill_count: int


class PartyLedgerRow(BaseModel):
    """One party's ledger position with ageing of its outstanding bills."""

    party_id: int
    party_name: str
    party_type: str
    total_billed: Decimal
    total_paid: Decimal
    balance_due: Decimal
    buckets: list[AgeingBucket]


class PartyLedgerReport(BaseModel):
    """Receivables ageing across all parties with a balance, as of a date."""

    as_of: date
    entry_type: str
    total_balance_due: Decimal
    rows: list[PartyLedgerRow]


class SalesByItemRow(BaseModel):
    """Sales of one item in a period."""

    item_id: int
    sku: str
    name: str
    category: str
    quantity_sold: int
    taxable_revenue: Decimal


class SalesByItemReport(BaseModel):
    """Item-wise sales between two dates, best sellers first."""

    start_date: date
    end_date: date
    total_quantity: int
    total_taxable_revenue: Decimal
    rows: list[SalesByItemRow]
