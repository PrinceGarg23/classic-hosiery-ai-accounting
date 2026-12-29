"""Ledger entry queries and sales aggregates."""

from datetime import date
from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload

from app.core.constants import EntryType, PaymentStatus
from app.models.entry import EntryLine, LedgerEntry
from app.models.item import Item
from app.models.party import Party
from app.repositories.base import BaseRepository


class EntryRepository(BaseRepository[LedgerEntry]):
    """Data access for ledger entries (bills)."""

    model = LedgerEntry

    def get_with_lines(self, entry_id: int) -> LedgerEntry | None:
        """Fetch one bill with its lines eager-loaded."""
        stmt = (
            select(LedgerEntry)
            .options(selectinload(LedgerEntry.lines))
            .where(LedgerEntry.id == entry_id)
        )
        return self.db.scalar(stmt)

    def list_entries(
        self,
        entry_type: EntryType | None,
        skip: int,
        limit: int,
        *,
        search: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        status: PaymentStatus | None = None,
        party_id: int | None = None,
    ) -> list[LedgerEntry]:
        """List bills, newest first, with search and filters."""
        stmt = select(LedgerEntry).options(selectinload(LedgerEntry.lines))
        if entry_type is not None:
            stmt = stmt.where(LedgerEntry.entry_type == entry_type)
        if party_id is not None:
            stmt = stmt.where(LedgerEntry.party_id == party_id)
        if date_from is not None:
            stmt = stmt.where(LedgerEntry.entry_date >= date_from)
        if date_to is not None:
            stmt = stmt.where(LedgerEntry.entry_date <= date_to)
        if status is PaymentStatus.PAID:
            stmt = stmt.where(LedgerEntry.amount_paid >= LedgerEntry.total_amount)
        elif status is PaymentStatus.PARTIAL:
            stmt = stmt.where(
                LedgerEntry.amount_paid > 0,
                LedgerEntry.amount_paid < LedgerEntry.total_amount,
            )
        elif status is PaymentStatus.UNPAID:
            stmt = stmt.where(LedgerEntry.amount_paid == 0)
        if search:
            term = f"%{search.strip()}%"
            stmt = stmt.join(Party, Party.id == LedgerEntry.party_id).where(
                or_(
                    LedgerEntry.invoice_number.ilike(term),
                    LedgerEntry.notes.ilike(term),
                    Party.name.ilike(term),
                )
            )
        stmt = stmt.order_by(LedgerEntry.entry_date.desc(), LedgerEntry.id.desc())
        return list(self.db.scalars(stmt.offset(skip).limit(limit)))

    def total_between(self, entry_type: EntryType, start: date, end: date) -> Decimal:
        """Total bill value of one type between two dates (inclusive)."""
        value = self.db.scalar(
            select(func.coalesce(func.sum(LedgerEntry.total_amount), 0)).where(
                LedgerEntry.entry_type == entry_type,
                LedgerEntry.entry_date >= start,
                LedgerEntry.entry_date <= end,
            )
        )
        return Decimal(value or 0)

    def outstanding(self, entry_type: EntryType) -> Decimal:
        """Total unpaid balance for sale (receivables) or purchase (payables)."""
        value = self.db.scalar(
            select(
                func.coalesce(func.sum(LedgerEntry.total_amount - LedgerEntry.amount_paid), 0)
            ).where(LedgerEntry.entry_type == entry_type)
        )
        return Decimal(value or 0)

    def sales_between(self, start: date, end: date) -> Decimal:
        """Total sale-bill value between two dates (inclusive)."""
        value = self.db.scalar(
            select(func.coalesce(func.sum(LedgerEntry.total_amount), 0)).where(
                LedgerEntry.entry_type == EntryType.SALE,
                LedgerEntry.entry_date >= start,
                LedgerEntry.entry_date <= end,
            )
        )
        return Decimal(value or 0)

    def top_selling_item(self, since: date) -> tuple[Item, int, Decimal] | None:
        """Best-selling item since a date: (item, quantity, revenue)."""
        stmt = (
            select(
                Item,
                func.sum(EntryLine.quantity).label("qty"),
                func.sum(EntryLine.line_total).label("revenue"),
            )
            .join(EntryLine, EntryLine.item_id == Item.id)
            .join(LedgerEntry, LedgerEntry.id == EntryLine.entry_id)
            .where(
                LedgerEntry.entry_type == EntryType.SALE,
                LedgerEntry.entry_date >= since,
            )
            .group_by(Item.id)
            .order_by(func.sum(EntryLine.quantity).desc())
            .limit(1)
        )
        row = self.db.execute(stmt).first()
        if row is None:
            return None
        item, qty, revenue = row
        return item, int(qty or 0), Decimal(revenue or 0)

    def parties_with_dues(self, limit: int = 5) -> list[tuple[int, Decimal]]:
        """Customer party ids with the largest outstanding sale balances."""
        stmt = (
            select(
                LedgerEntry.party_id,
                func.sum(LedgerEntry.total_amount - LedgerEntry.amount_paid).label("due"),
            )
            .where(LedgerEntry.entry_type == EntryType.SALE)
            .group_by(LedgerEntry.party_id)
            .having(func.sum(LedgerEntry.total_amount - LedgerEntry.amount_paid) > 0)
            .order_by(func.sum(LedgerEntry.total_amount - LedgerEntry.amount_paid).desc())
            .limit(limit)
        )
        return [(party_id, Decimal(due or 0)) for party_id, due in self.db.execute(stmt)]
