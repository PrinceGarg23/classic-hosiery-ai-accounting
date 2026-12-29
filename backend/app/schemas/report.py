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


class Gstr1Row(BaseModel):
    """One outward-supply invoice in GSTR-1 style (B2B/B2C split)."""

    entry_id: int
    invoice_date: date
    invoice_number: str | None
    party_name: str
    party_gstin: str | None
    supply_type: str  # B2B when the party has a GSTIN, else B2C
    place_of_supply: str
    taxable_value: Decimal
    cgst_amount: Decimal
    sgst_amount: Decimal
    igst_amount: Decimal
    total_tax: Decimal
    total_amount: Decimal


class HsnSummaryRow(BaseModel):
    """HSN-wise outward summary (GSTR-1 Table 12 style)."""

    hsn_code: str
    quantity: int
    taxable_value: Decimal
    total_tax: Decimal


class Gstr1Report(BaseModel):
    """Monthly outward supplies register for GSTR-1 preparation.

    Information only — reconcile with the accountant before filing.
    """

    year: int
    month: int
    invoice_count: int
    b2b_taxable_value: Decimal
    b2c_taxable_value: Decimal
    total_taxable_value: Decimal
    total_tax: Decimal
    total_amount: Decimal
    rows: list[Gstr1Row]
    hsn_summary: list[HsnSummaryRow]


class Gstr3bSection(BaseModel):
    """One GSTR-3B style section (outward supplies / ITC)."""

    section: str
    taxable_value: Decimal
    cgst_amount: Decimal
    sgst_amount: Decimal
    igst_amount: Decimal
    total_tax: Decimal


class Gstr3bReport(BaseModel):
    """Monthly GSTR-3B style summary: output tax, ITC, net payable."""

    year: int
    month: int
    outward: Gstr3bSection
    input_credit: Gstr3bSection
    net_cgst_payable: Decimal
    net_sgst_payable: Decimal
    net_igst_payable: Decimal
    net_tax_payable: Decimal


class ProfitReport(BaseModel):
    """Monthly profit estimate: sales - COGS - expenses.

    COGS uses each product's current purchase price, so this is an
    estimate for management decisions, not audited profit.
    """

    year: int
    month: int
    sales_taxable_value: Decimal
    cost_of_goods_sold: Decimal
    gross_profit: Decimal
    total_expenses: Decimal
    net_profit_estimate: Decimal
    gross_margin_percent: Decimal
    net_margin_percent: Decimal


class StatementRow(BaseModel):
    """One dated line on a party statement with running balance."""

    row_date: date
    description: str
    debit: Decimal
    credit: Decimal
    balance: Decimal


class PartyStatement(BaseModel):
    """Party statement: opening balance, bills, payments, closing due."""

    party_id: int
    party_name: str
    party_type: str
    party_gstin: str | None
    party_phone: str | None
    opening_balance: Decimal
    total_billed: Decimal
    total_paid: Decimal
    closing_balance: Decimal
    rows: list[StatementRow]


class OutstandingReminder(BaseModel):
    """WhatsApp reminder payload for a party with an outstanding balance."""

    party_id: int
    party_name: str
    outstanding_amount: Decimal
    whatsapp_url: str
    message: str
    party_phone: str | None
    note: str
