"""Global search across parties, products, invoices and expenses."""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.constants import SEARCH_RESULT_LIMIT
from app.models.entry import LedgerEntry
from app.models.expense import Expense
from app.models.item import Item
from app.models.party import Party
from app.schemas.search import GlobalSearchResult, SearchHit
from app.utils.money import format_inr


class SearchService:
    """One query box for the whole shop (Ctrl/Cmd+K in the UI)."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def search(self, query: str) -> GlobalSearchResult:
        """Case-insensitive contains search, capped per group."""
        term = query.strip()
        if len(term) < 2:
            return GlobalSearchResult(query=term, parties=[], items=[], entries=[], expenses=[])
        pattern = f"%{term}%"
        parties = list(
            self.db.scalars(
                select(Party)
                .where(
                    or_(
                        Party.name.ilike(pattern),
                        Party.phone.ilike(pattern),
                        Party.gstin.ilike(pattern),
                        Party.city.ilike(pattern),
                    )
                )
                .limit(SEARCH_RESULT_LIMIT)
            )
        )
        items = list(
            self.db.scalars(
                select(Item)
                .where(
                    or_(
                        Item.name.ilike(pattern),
                        Item.sku.ilike(pattern),
                        Item.category.ilike(pattern),
                    )
                )
                .limit(SEARCH_RESULT_LIMIT)
            )
        )
        entries = list(
            self.db.scalars(
                select(LedgerEntry)
                .join(Party, Party.id == LedgerEntry.party_id)
                .where(
                    or_(
                        LedgerEntry.invoice_number.ilike(pattern),
                        LedgerEntry.notes.ilike(pattern),
                        Party.name.ilike(pattern),
                    )
                )
                .order_by(LedgerEntry.entry_date.desc())
                .limit(SEARCH_RESULT_LIMIT)
            )
        )
        expenses = list(
            self.db.scalars(
                select(Expense)
                .where(
                    or_(
                        Expense.vendor_name.ilike(pattern),
                        Expense.notes.ilike(pattern),
                    )
                )
                .order_by(Expense.expense_date.desc())
                .limit(SEARCH_RESULT_LIMIT)
            )
        )
        return GlobalSearchResult(
            query=term,
            parties=[
                SearchHit(
                    kind="party",
                    id=p.id,
                    title=p.name,
                    subtitle=f"{p.party_type.value.title()}"
                    + (f" · {p.city}" if p.city else "")
                    + (f" · {p.phone}" if p.phone else ""),
                )
                for p in parties
            ],
            items=[
                SearchHit(
                    kind="item",
                    id=i.id,
                    title=i.name,
                    subtitle=f"{i.sku} · Stock {i.stock_quantity} {i.unit}",
                )
                for i in items
            ],
            entries=[
                SearchHit(
                    kind="entry",
                    id=e.id,
                    title=f"{e.entry_type.value.title()} {e.invoice_number or e.id}",
                    subtitle=f"{e.party.name if e.party else ''} · "
                    f"{e.entry_date.isoformat()} · {format_inr(e.total_amount)}",
                )
                for e in entries
            ],
            expenses=[
                SearchHit(
                    kind="expense",
                    id=x.id,
                    title=f"{x.category.value.title()} expense",
                    subtitle=f"{x.expense_date.isoformat()} · {format_inr(x.amount)}"
                    + (f" · {x.vendor_name}" if x.vendor_name else ""),
                )
                for x in expenses
            ],
        )
