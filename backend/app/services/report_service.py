"""Report business logic: GST summary, party ledger ageing, sales by item.

All figures derive from ledger entries only, so reports always reconcile
with bills and stock. Money stays ``Decimal`` end to end.
"""

import calendar
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.constants import AGEING_BUCKETS, ZERO_MONEY, EntryType
from app.core.exceptions import ValidationError
from app.models.entry import EntryLine, LedgerEntry
from app.models.item import Item
from app.models.party import Party
from app.schemas.report import (
    AgeingBucket,
    GstSummary,
    GstSummaryRow,
    PartyLedgerReport,
    PartyLedgerRow,
    SalesByItemReport,
    SalesByItemRow,
)
from app.utils.money import to_money


class ReportService:
    """Read-only reporting queries over the ledger."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # --- GST summary -------------------------------------------------------
    def gst_summary(self, year: int, month: int) -> GstSummary:
        """Output vs input tax for one calendar month."""
        if not 1 <= month <= 12:
            raise ValidationError("month must be between 1 and 12")
        start = date(year, month, 1)
        end = date(year, month, calendar.monthrange(year, month)[1])
        sales = self._gst_row(EntryType.SALE, start, end)
        purchases = self._gst_row(EntryType.PURCHASE, start, end)
        return GstSummary(
            year=year,
            month=month,
            sales=sales,
            purchases=purchases,
            net_tax_payable=to_money(sales.total_tax - purchases.total_tax),
        )

    def _gst_row(self, entry_type: EntryType, start: date, end: date) -> GstSummaryRow:
        row = self.db.execute(
            select(
                func.count(LedgerEntry.id),
                func.coalesce(func.sum(LedgerEntry.subtotal), 0),
                func.coalesce(func.sum(LedgerEntry.cgst_amount), 0),
                func.coalesce(func.sum(LedgerEntry.sgst_amount), 0),
                func.coalesce(func.sum(LedgerEntry.igst_amount), 0),
                func.coalesce(func.sum(LedgerEntry.total_amount), 0),
            ).where(
                LedgerEntry.entry_type == entry_type,
                LedgerEntry.entry_date >= start,
                LedgerEntry.entry_date <= end,
            )
        ).one()
        cgst, sgst, igst = (to_money(Decimal(v or 0)) for v in row[2:5])
        return GstSummaryRow(
            entry_type=entry_type.value,
            bill_count=int(row[0] or 0),
            taxable_value=to_money(Decimal(row[1] or 0)),
            cgst_amount=cgst,
            sgst_amount=sgst,
            igst_amount=igst,
            total_tax=to_money(cgst + sgst + igst),
            total_amount=to_money(Decimal(row[5] or 0)),
        )

    # --- Party ledger / receivables ageing --------------------------------------
    def party_ledger(
        self, entry_type: EntryType = EntryType.SALE, as_of: date | None = None
    ) -> PartyLedgerReport:
        """Per-party outstanding balance split into ageing buckets.

        Sale = receivables owed by customers; purchase = what we owe suppliers.
        Only parties with a positive balance are listed, largest first.
        """
        reference = as_of or date.today()
        entries = list(
            self.db.scalars(
                select(LedgerEntry)
                .where(LedgerEntry.entry_type == entry_type)
                .order_by(LedgerEntry.entry_date)
            )
        )
        parties = {p.id: p for p in self.db.scalars(select(Party))}

        grouped: dict[int, list[LedgerEntry]] = {}
        for entry in entries:
            grouped.setdefault(entry.party_id, []).append(entry)

        rows: list[PartyLedgerRow] = []
        for party_id, party_entries in grouped.items():
            party = parties.get(party_id)
            if party is None:  # pragma: no cover - FK integrity
                continue
            total_billed = sum((e.total_amount for e in party_entries), ZERO_MONEY)
            total_paid = sum((e.amount_paid for e in party_entries), ZERO_MONEY)
            balance = to_money(total_billed - total_paid)
            if balance <= 0:
                continue
            buckets = []
            for label, max_age in AGEING_BUCKETS:
                amount, count = ZERO_MONEY, 0
                for entry in party_entries:
                    if entry.balance_due <= 0:
                        continue
                    age = (reference - entry.entry_date).days
                    lower_ok = True
                    # Bucket = (previous max, this max]; first bucket from 0.
                    idx = [b[0] for b in AGEING_BUCKETS].index(label)
                    if idx > 0:
                        prev_max = AGEING_BUCKETS[idx - 1][1]
                        lower_ok = prev_max is not None and age > prev_max
                    upper_ok = max_age is None or age <= max_age
                    if lower_ok and upper_ok:
                        amount += entry.balance_due
                        count += 1
                buckets.append(AgeingBucket(label=label, amount=to_money(amount), bill_count=count))
            rows.append(
                PartyLedgerRow(
                    party_id=party.id,
                    party_name=party.name,
                    party_type=party.party_type.value,
                    total_billed=to_money(total_billed),
                    total_paid=to_money(total_paid),
                    balance_due=balance,
                    buckets=buckets,
                )
            )
        rows.sort(key=lambda r: r.balance_due, reverse=True)
        return PartyLedgerReport(
            as_of=reference,
            entry_type=entry_type.value,
            total_balance_due=to_money(sum((r.balance_due for r in rows), ZERO_MONEY)),
            rows=rows,
        )

    # --- Sales by item -------------------------------------------------------
    def sales_by_item(self, start: date, end: date) -> SalesByItemReport:
        """Item-wise quantity and taxable revenue for a period."""
        if end < start:
            raise ValidationError("end_date must be on or after start_date")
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
                LedgerEntry.entry_date >= start,
                LedgerEntry.entry_date <= end,
            )
            .group_by(Item.id)
            .order_by(func.sum(EntryLine.line_total).desc())
        )
        rows = [
            SalesByItemRow(
                item_id=item.id,
                sku=item.sku,
                name=item.name,
                category=item.category,
                quantity_sold=int(qty or 0),
                taxable_revenue=to_money(Decimal(revenue or 0)),
            )
            for item, qty, revenue in self.db.execute(stmt)
        ]
        return SalesByItemReport(
            start_date=start,
            end_date=end,
            total_quantity=sum(r.quantity_sold for r in rows),
            total_taxable_revenue=to_money(sum((r.taxable_revenue for r in rows), ZERO_MONEY)),
            rows=rows,
        )
