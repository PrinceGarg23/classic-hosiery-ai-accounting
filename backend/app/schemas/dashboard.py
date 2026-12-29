"""Dashboard summary schema."""

from decimal import Decimal

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    """Headline numbers for the shop dashboard."""

    total_parties: int
    total_items: int
    stock_value: Decimal
    receivables: Decimal  # receivables owed by customers
    payables: Decimal  # what we owe suppliers
    sales_today: Decimal
    sales_this_month: Decimal
    sales_in_range: Decimal = Decimal("0.00")
    purchases_in_range: Decimal = Decimal("0.00")
    low_stock_count: int
