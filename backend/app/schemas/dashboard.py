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
    low_stock_count: int
