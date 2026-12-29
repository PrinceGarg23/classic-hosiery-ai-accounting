"""Report business logic: GST summary, party ledger ageing, sales by item.

All figures derive from ledger entries only, so reports always reconcile
with bills and stock. Money stays ``Decimal`` end to end.
"""

import calendar
import csv
import io
import re
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.constants import (
    AGEING_BUCKETS,
    BRAND_NAME,
    DEFAULT_COUNTRY_CODE,
    GSTR1_CSV_FIELDS,
    GSTR3B_CSV_FIELDS,
    WHATSAPP_SHARE_BASE_URL,
    ZERO_MONEY,
    EntryType,
)
from app.core.exceptions import NotFoundError, ValidationError
from app.models.entry import EntryLine, LedgerEntry
from app.models.expense import Expense
from app.models.item import Item
from app.models.party import Party
from app.models.payment import Payment
from app.schemas.report import (
    AgeingBucket,
    Gstr1Report,
    Gstr1Row,
    Gstr3bReport,
    Gstr3bSection,
    GstSummary,
    GstSummaryRow,
    HsnSummaryRow,
    OutstandingReminder,
    PartyLedgerReport,
    PartyLedgerRow,
    PartyStatement,
    ProfitReport,
    SalesByItemReport,
    SalesByItemRow,
    StatementRow,
)
from app.utils.money import format_inr, to_money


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

    # --- GSTR-1 style outward register --------------------------------------
    def _month_range(self, year: int, month: int) -> tuple[date, date]:
        if not 1 <= month <= 12:
            raise ValidationError("month must be between 1 and 12")
        return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])

    def gstr1(self, year: int, month: int) -> Gstr1Report:
        """Outward supplies for a month, B2B/B2C split, HSN summary."""
        start, end = self._month_range(year, month)
        entries = list(
            self.db.scalars(
                select(LedgerEntry)
                .where(
                    LedgerEntry.entry_type == EntryType.SALE,
                    LedgerEntry.entry_date >= start,
                    LedgerEntry.entry_date <= end,
                )
                .order_by(LedgerEntry.entry_date, LedgerEntry.id)
            )
        )
        rows: list[Gstr1Row] = []
        for entry in entries:
            party = entry.party
            total_tax = to_money(entry.cgst_amount + entry.sgst_amount + entry.igst_amount)
            rows.append(
                Gstr1Row(
                    entry_id=entry.id,
                    invoice_date=entry.entry_date,
                    invoice_number=entry.invoice_number,
                    party_name=party.name if party else "",
                    party_gstin=party.gstin if party else None,
                    supply_type="B2B" if party and party.gstin else "B2C",
                    place_of_supply=party.state_code if party else "",
                    taxable_value=to_money(entry.subtotal),
                    cgst_amount=to_money(entry.cgst_amount),
                    sgst_amount=to_money(entry.sgst_amount),
                    igst_amount=to_money(entry.igst_amount),
                    total_tax=total_tax,
                    total_amount=to_money(entry.total_amount),
                )
            )
        hsn_rows = self.db.execute(
            select(
                Item.hsn_code,
                func.sum(EntryLine.quantity),
                func.sum(EntryLine.line_total),
                func.sum(EntryLine.line_total * EntryLine.gst_rate / 100),
            )
            .join(EntryLine, EntryLine.item_id == Item.id)
            .join(LedgerEntry, LedgerEntry.id == EntryLine.entry_id)
            .where(
                LedgerEntry.entry_type == EntryType.SALE,
                LedgerEntry.entry_date >= start,
                LedgerEntry.entry_date <= end,
            )
            .group_by(Item.hsn_code)
            .order_by(Item.hsn_code)
        ).all()
        return Gstr1Report(
            year=year,
            month=month,
            invoice_count=len(rows),
            b2b_taxable_value=to_money(
                sum((r.taxable_value for r in rows if r.supply_type == "B2B"), ZERO_MONEY)
            ),
            b2c_taxable_value=to_money(
                sum((r.taxable_value for r in rows if r.supply_type == "B2C"), ZERO_MONEY)
            ),
            total_taxable_value=to_money(sum((r.taxable_value for r in rows), ZERO_MONEY)),
            total_tax=to_money(sum((r.total_tax for r in rows), ZERO_MONEY)),
            total_amount=to_money(sum((r.total_amount for r in rows), ZERO_MONEY)),
            rows=rows,
            hsn_summary=[
                HsnSummaryRow(
                    hsn_code=hsn,
                    quantity=int(qty or 0),
                    taxable_value=to_money(Decimal(taxable or 0)),
                    total_tax=to_money(Decimal(tax or 0)),
                )
                for hsn, qty, taxable, tax in hsn_rows
            ],
        )

    def gstr1_csv(self, year: int, month: int) -> str:
        """GSTR-1 register as CSV text for the accountant."""
        report = self.gstr1(year, month)
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=GSTR1_CSV_FIELDS)
        writer.writeheader()
        for row in report.rows:
            writer.writerow(
                {
                    "invoice_date": row.invoice_date.isoformat(),
                    "invoice_number": row.invoice_number or row.entry_id,
                    "party_name": row.party_name,
                    "party_gstin": row.party_gstin or "",
                    "supply_type": row.supply_type,
                    "place_of_supply": row.place_of_supply,
                    "taxable_value": row.taxable_value,
                    "cgst_amount": row.cgst_amount,
                    "sgst_amount": row.sgst_amount,
                    "igst_amount": row.igst_amount,
                    "total_tax": row.total_tax,
                    "total_amount": row.total_amount,
                }
            )
        return buffer.getvalue()

    # --- GSTR-3B style summary ------------------------------------------------
    def gstr3b(self, year: int, month: int) -> Gstr3bReport:
        """Outward tax vs input credit with per-head net payable."""
        summary = self.gst_summary(year, month)
        outward = Gstr3bSection(
            section="Outward taxable supplies",
            taxable_value=summary.sales.taxable_value,
            cgst_amount=summary.sales.cgst_amount,
            sgst_amount=summary.sales.sgst_amount,
            igst_amount=summary.sales.igst_amount,
            total_tax=summary.sales.total_tax,
        )
        credit = Gstr3bSection(
            section="Eligible input tax credit",
            taxable_value=summary.purchases.taxable_value,
            cgst_amount=summary.purchases.cgst_amount,
            sgst_amount=summary.purchases.sgst_amount,
            igst_amount=summary.purchases.igst_amount,
            total_tax=summary.purchases.total_tax,
        )
        return Gstr3bReport(
            year=year,
            month=month,
            outward=outward,
            input_credit=credit,
            net_cgst_payable=to_money(outward.cgst_amount - credit.cgst_amount),
            net_sgst_payable=to_money(outward.sgst_amount - credit.sgst_amount),
            net_igst_payable=to_money(outward.igst_amount - credit.igst_amount),
            net_tax_payable=summary.net_tax_payable,
        )

    def gstr3b_csv(self, year: int, month: int) -> str:
        """GSTR-3B summary as CSV text."""
        report = self.gstr3b(year, month)
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=GSTR3B_CSV_FIELDS)
        writer.writeheader()
        for section in (report.outward, report.input_credit):
            writer.writerow(
                {
                    "section": section.section,
                    "taxable_value": section.taxable_value,
                    "cgst_amount": section.cgst_amount,
                    "sgst_amount": section.sgst_amount,
                    "igst_amount": section.igst_amount,
                    "total_tax": section.total_tax,
                }
            )
        writer.writerow(
            {
                "section": "Net tax payable",
                "taxable_value": "",
                "cgst_amount": report.net_cgst_payable,
                "sgst_amount": report.net_sgst_payable,
                "igst_amount": report.net_igst_payable,
                "total_tax": report.net_tax_payable,
            }
        )
        return buffer.getvalue()

    # --- Profit estimate --------------------------------------------------------
    def profit(self, year: int, month: int) -> ProfitReport:
        """Sales - COGS (purchase price) - expenses for one month."""
        start, end = self._month_range(year, month)
        sales_value = self.db.scalar(
            select(func.coalesce(func.sum(LedgerEntry.subtotal), 0)).where(
                LedgerEntry.entry_type == EntryType.SALE,
                LedgerEntry.entry_date >= start,
                LedgerEntry.entry_date <= end,
            )
        )
        cogs_value = self.db.scalar(
            select(func.coalesce(func.sum(EntryLine.quantity * Item.purchase_price), 0))
            .join(Item, Item.id == EntryLine.item_id)
            .join(LedgerEntry, LedgerEntry.id == EntryLine.entry_id)
            .where(
                LedgerEntry.entry_type == EntryType.SALE,
                LedgerEntry.entry_date >= start,
                LedgerEntry.entry_date <= end,
            )
        )
        expenses_value = self.db.scalar(
            select(func.coalesce(func.sum(Expense.amount), 0)).where(
                Expense.expense_date >= start, Expense.expense_date <= end
            )
        )
        sales = to_money(Decimal(sales_value or 0))
        cogs = to_money(Decimal(cogs_value or 0))
        expenses = to_money(Decimal(expenses_value or 0))
        gross = to_money(sales - cogs)
        net = to_money(gross - expenses)

        def margin(value: Decimal) -> Decimal:
            if sales <= 0:
                return ZERO_MONEY
            return to_money(value * Decimal("100") / sales)

        return ProfitReport(
            year=year,
            month=month,
            sales_taxable_value=sales,
            cost_of_goods_sold=cogs,
            gross_profit=gross,
            total_expenses=expenses,
            net_profit_estimate=net,
            gross_margin_percent=margin(gross),
            net_margin_percent=margin(net),
        )

    # --- Party statement + reminder --------------------------------------------
    def party_statement(self, party_id: int) -> PartyStatement:
        """Chronological bills/payments with running outstanding balance."""
        party = self.db.get(Party, party_id)
        if party is None:
            raise NotFoundError(f"Party {party_id} not found")
        entries = list(
            self.db.scalars(
                select(LedgerEntry)
                .where(LedgerEntry.party_id == party_id)
                .order_by(LedgerEntry.entry_date, LedgerEntry.id)
            )
        )
        payments = list(
            self.db.scalars(
                select(Payment)
                .where(Payment.party_id == party_id)
                .order_by(Payment.payment_date, Payment.id)
            )
        )
        events: list[tuple[date, int, str, Decimal, Decimal]] = []
        for entry in entries:
            label = entry.invoice_number or str(entry.id)
            events.append(
                (
                    entry.entry_date,
                    0,
                    f"{entry.entry_type.value.title()} bill {label}",
                    to_money(entry.total_amount),
                    ZERO_MONEY,
                )
            )
        # Bills created before payment rows existed carry amount_paid only;
        # statements then show the bill total and closing reconciles via
        # total_paid below. New bills always create payment rows.
        for payment in payments:
            events.append(
                (
                    payment.payment_date,
                    1,
                    f"{payment.direction.value.title()} via {payment.mode.value}"
                    + (f" ({payment.reference})" if payment.reference else ""),
                    ZERO_MONEY,
                    to_money(payment.amount),
                )
            )
        events.sort(key=lambda event: (event[0], event[1]))
        balance = to_money(party.opening_balance)
        rows: list[StatementRow] = []
        if balance:
            rows.append(
                StatementRow(
                    row_date=events[0][0] if events else date.today(),
                    description="Opening balance",
                    debit=balance,
                    credit=ZERO_MONEY,
                    balance=balance,
                )
            )
        for row_date, _order, description, debit, credit in events:
            balance = to_money(balance + debit - credit)
            rows.append(
                StatementRow(
                    row_date=row_date,
                    description=description,
                    debit=debit,
                    credit=credit,
                    balance=balance,
                )
            )
        total_billed = to_money(sum((e.total_amount for e in entries), ZERO_MONEY))
        total_paid = to_money(sum((e.amount_paid for e in entries), ZERO_MONEY))
        closing = to_money(party.opening_balance + total_billed - total_paid)
        return PartyStatement(
            party_id=party.id,
            party_name=party.name,
            party_type=party.party_type.value,
            party_gstin=party.gstin,
            party_phone=party.phone,
            opening_balance=to_money(party.opening_balance),
            total_billed=total_billed,
            total_paid=total_paid,
            closing_balance=closing,
            rows=rows,
        )

    def outstanding_reminder(self, party_id: int) -> OutstandingReminder:
        """WhatsApp reminder link for the party's outstanding balance."""
        statement = self.party_statement(party_id)
        outstanding = statement.closing_balance
        if outstanding > 0:
            message = (
                f"Hello {statement.party_name},\n"
                f"This is a gentle reminder from {BRAND_NAME}. "
                f"An amount of {format_inr(outstanding)} is outstanding on your account. "
                "Please arrange payment at your earliest convenience. Thank you."
            )
            note = "Opens WhatsApp with the reminder pre-filled; review before sending."
        else:
            message = (
                f"Hello {statement.party_name},\n"
                f"Your account with {BRAND_NAME} is fully settled. Thank you for your business."
            )
            note = "No outstanding balance; this is a settlement confirmation message."
        phone = re.sub(r"\D", "", statement.party_phone or "")
        if len(phone) == 10:
            phone = DEFAULT_COUNTRY_CODE + phone
        from urllib.parse import quote

        url = (
            f"{WHATSAPP_SHARE_BASE_URL}/{phone}?text={quote(message)}"
            if phone
            else f"{WHATSAPP_SHARE_BASE_URL}/?text={quote(message)}"
        )
        return OutstandingReminder(
            party_id=party_id,
            party_name=statement.party_name,
            outstanding_amount=outstanding,
            whatsapp_url=url,
            message=message,
            party_phone=statement.party_phone,
            note=note,
        )
