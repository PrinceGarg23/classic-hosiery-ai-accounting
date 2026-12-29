"""Dashboard aggregates."""

from datetime import date

from sqlalchemy.orm import Session

from app.core.constants import EntryType
from app.repositories.entry_repository import EntryRepository
from app.repositories.item_repository import ItemRepository
from app.repositories.party_repository import PartyRepository
from app.schemas.dashboard import DashboardSummary, LowStockAlert
from app.services.expense_service import ExpenseService
from app.utils.dates import month_start
from app.utils.money import to_money


class DashboardService:
    """Headline numbers for the shop dashboard."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.parties = PartyRepository(db)
        self.items = ItemRepository(db)
        self.entries = EntryRepository(db)

    def summary(
        self, today: date | None = None, date_from: date | None = None, date_to: date | None = None
    ) -> DashboardSummary:
        """Compute the dashboard summary as of ``today`` (default: now)."""
        reference = today or date.today()
        range_start = date_from or month_start(reference)
        range_end = date_to or reference
        alerts = self.items.low_stock_alerts()
        return DashboardSummary(
            total_parties=self.parties.count(),
            total_items=self.items.count(),
            stock_value=to_money(self.items.total_stock_value()),
            receivables=to_money(self.entries.outstanding(EntryType.SALE)),
            payables=to_money(self.entries.outstanding(EntryType.PURCHASE)),
            sales_today=to_money(self.entries.sales_between(reference, reference)),
            sales_this_month=to_money(
                self.entries.sales_between(month_start(reference), reference)
            ),
            sales_in_range=to_money(
                self.entries.total_between(EntryType.SALE, range_start, range_end)
            ),
            purchases_in_range=to_money(
                self.entries.total_between(EntryType.PURCHASE, range_start, range_end)
            ),
            expenses_in_range=ExpenseService(self.db).total_between(range_start, range_end),
            expenses_this_month=ExpenseService(self.db).total_between(
                month_start(reference), reference
            ),
            low_stock_count=len(alerts),
            low_stock_items=[
                LowStockAlert(
                    item_id=item.id,
                    sku=item.sku,
                    name=item.name,
                    stock_quantity=item.stock_quantity,
                    reorder_level=item.reorder_level,
                    unit=item.unit,
                )
                for item in alerts
            ],
        )
