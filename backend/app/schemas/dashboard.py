"""Dashboard summary schema."""

from decimal import Decimal

from pydantic import BaseModel


class LowStockAlert(BaseModel):
    """One product at/below its reorder level."""

    item_id: int
    sku: str
    name: str
    stock_quantity: int
    reorder_level: int
    unit: str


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
    expenses_in_range: Decimal = Decimal("0.00")
    expenses_this_month: Decimal = Decimal("0.00")
    low_stock_count: int
    low_stock_items: list[LowStockAlert] = []
