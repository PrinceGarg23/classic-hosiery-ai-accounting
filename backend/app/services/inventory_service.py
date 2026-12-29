"""Inventory-plus business logic: purchase orders, notes, labels, closing.

Stock and GST rules stay consistent with bills:
- A purchase order alone never moves stock; goods receipt creates a real
  purchase bill through ``EntryService`` (GST + stock in).
- A credit note (sales return) puts stock back and reduces the receivable;
  a debit note (purchase return) takes stock out and reduces the payable.
  Note value cannot exceed the bill's balance due — fully paid bills need a
  refund entry instead, which keeps the payments ledger truthful.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.constants import (
    ZERO_MONEY,
    AuditAction,
    AuditEntity,
    EntryType,
    NoteType,
    PaymentDirection,
    PaymentMode,
    PurchaseOrderStatus,
)
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.entry import LedgerEntry
from app.models.expense import Expense
from app.models.item import Item
from app.models.note import CreditDebitNote, NoteLine
from app.models.payment import Payment
from app.models.purchase_order import PurchaseOrder, PurchaseOrderLine
from app.models.user import User
from app.repositories.item_repository import ItemRepository
from app.repositories.party_repository import PartyRepository
from app.schemas.entry import EntryCreate, EntryLineCreate
from app.schemas.inventory import (
    CashModeSummary,
    DailyClosingReport,
    GoodsReceiptCreate,
    GoodsReceiptResult,
    NoteCreate,
    ProductLabel,
    PurchaseOrderCreate,
    PurchaseOrderRead,
)
from app.services.audit_service import record_audit
from app.services.entry_service import EntryService
from app.services.gst_service import compute_gst
from app.services.settings_service import SettingsService
from app.utils.money import to_money


class InventoryService:
    """Purchase orders, goods receipts, notes, labels, daily closing."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.items = ItemRepository(db)
        self.parties = PartyRepository(db)

    # --- Purchase orders ----------------------------------------------------
    def create_purchase_order(
        self, payload: PurchaseOrderCreate, actor: User | None = None
    ) -> PurchaseOrder:
        """Create an order to a supplier (no stock movement yet)."""
        party = self.parties.get_by_id(payload.party_id)
        if party is None:
            raise NotFoundError(f"Party {payload.party_id} not found")
        order = PurchaseOrder(
            party_id=party.id,
            order_date=payload.order_date,
            expected_date=payload.expected_date,
            reference=payload.reference,
            notes=payload.notes,
            created_by_user_id=actor.id if actor else None,
        )
        for line in payload.lines:
            item = self.items.get_by_id(line.item_id)
            if item is None:
                raise NotFoundError(f"Item {line.item_id} not found")
            order.lines.append(
                PurchaseOrderLine(
                    item_id=item.id,
                    quantity_ordered=line.quantity,
                    unit_price=to_money(line.unit_price),
                    line_total=to_money(line.unit_price * line.quantity),
                )
            )
        self.db.add(order)
        self.db.flush()
        record_audit(
            self.db,
            actor,
            AuditAction.CREATED,
            AuditEntity.PURCHASE_ORDER,
            order.id,
            f"Purchase order created for {party.name}, value {order.total_amount}",
        )
        self.db.commit()
        return self.get_purchase_order(order.id)

    def get_purchase_order(self, order_id: int) -> PurchaseOrder:
        """Fetch one purchase order with lines or raise."""
        order = self.db.scalar(
            select(PurchaseOrder)
            .options(selectinload(PurchaseOrder.lines))
            .where(PurchaseOrder.id == order_id)
        )
        if order is None:
            raise NotFoundError(f"Purchase order {order_id} not found")
        return order

    def list_purchase_orders(
        self, status: PurchaseOrderStatus | None, skip: int, limit: int
    ) -> list[PurchaseOrder]:
        """List purchase orders, newest first, optionally by status."""
        stmt = (
            select(PurchaseOrder)
            .options(selectinload(PurchaseOrder.lines))
            .order_by(PurchaseOrder.order_date.desc(), PurchaseOrder.id.desc())
            .offset(skip)
            .limit(limit)
        )
        if status is not None:
            stmt = stmt.where(PurchaseOrder.status == status)
        return list(self.db.scalars(stmt))

    def cancel_purchase_order(self, order_id: int, actor: User | None = None) -> PurchaseOrder:
        """Cancel an order that has received nothing yet."""
        order = self.get_purchase_order(order_id)
        if any(line.quantity_received > 0 for line in order.lines):
            raise ConflictError("Cannot cancel: goods have already been received")
        order.status = PurchaseOrderStatus.CANCELLED
        record_audit(
            self.db,
            actor,
            AuditAction.UPDATED,
            AuditEntity.PURCHASE_ORDER,
            order.id,
            "Purchase order cancelled",
        )
        self.db.commit()
        return self.get_purchase_order(order.id)

    def receive_goods(
        self, order_id: int, payload: GoodsReceiptCreate, actor: User | None = None
    ) -> GoodsReceiptResult:
        """Convert received quantities into a purchase bill (GST + stock in)."""
        order = self.get_purchase_order(order_id)
        if order.status in (PurchaseOrderStatus.CANCELLED, PurchaseOrderStatus.RECEIVED):
            raise ConflictError(f"Purchase order is {order.status.value}; cannot receive")
        by_id = {line.id: line for line in order.lines}
        entry_lines: list[EntryLineCreate] = []
        for receipt in payload.lines:
            line = by_id.get(receipt.line_id)
            if line is None:
                raise NotFoundError(f"Purchase order line {receipt.line_id} not found")
            if receipt.quantity > line.quantity_pending:
                raise ValidationError(
                    f"Received quantity exceeds pending quantity for line {line.id} "
                    f"({line.quantity_pending} pending)"
                )
            entry_lines.append(
                EntryLineCreate(
                    item_id=line.item_id,
                    quantity=receipt.quantity,
                    unit_price=line.unit_price,
                )
            )
        entry = EntryService(self.db).create_entry(
            EntryCreate(
                entry_type=EntryType.PURCHASE,
                party_id=order.party_id,
                entry_date=payload.receipt_date,
                invoice_number=payload.invoice_number,
                amount_paid=payload.amount_paid,
                notes=f"Goods receipt against purchase order #{order.id}",
                lines=entry_lines,
            ),
            actor=actor,
        )
        order = self.get_purchase_order(order_id)
        by_id = {line.id: line for line in order.lines}
        for receipt in payload.lines:
            by_id[receipt.line_id].quantity_received += receipt.quantity
        order.status = (
            PurchaseOrderStatus.RECEIVED
            if all(line.quantity_pending == 0 for line in order.lines)
            else PurchaseOrderStatus.PARTIALLY_RECEIVED
        )
        record_audit(
            self.db,
            actor,
            AuditAction.UPDATED,
            AuditEntity.PURCHASE_ORDER,
            order.id,
            f"Goods received; purchase bill #{entry.id} created, status {order.status.value}",
        )
        self.db.commit()
        return GoodsReceiptResult(
            purchase_order=PurchaseOrderRead.model_validate(self.get_purchase_order(order.id)),
            entry_id=entry.id,
        )

    # --- Credit / debit notes -------------------------------------------------
    def create_note(self, payload: NoteCreate, actor: User | None = None) -> CreditDebitNote:
        """Record a sales return (credit) or purchase return (debit)."""
        entry = self.db.scalar(
            select(LedgerEntry)
            .options(selectinload(LedgerEntry.lines))
            .where(LedgerEntry.id == payload.entry_id)
        )
        if entry is None:
            raise NotFoundError(f"Entry {payload.entry_id} not found")
        expected = EntryType.SALE if payload.note_type == NoteType.CREDIT else EntryType.PURCHASE
        if entry.entry_type != expected:
            kind = (
                "credit note needs a sale bill"
                if expected == EntryType.SALE
                else ("debit note needs a purchase bill")
            )
            raise ValidationError(kind)
        party = self.parties.get_by_id(entry.party_id)
        original = {line.item_id: line for line in entry.lines}
        already_returned: dict[int, int] = {}
        for note in self.db.scalars(
            select(CreditDebitNote)
            .options(selectinload(CreditDebitNote.lines))
            .where(CreditDebitNote.entry_id == entry.id)
        ):
            for line in note.lines:
                already_returned[line.item_id] = (
                    already_returned.get(line.item_id, 0) + line.quantity
                )

        resolved: list[tuple[Item, int, Decimal, Decimal]] = []
        for line in payload.lines:
            item = self.items.get_by_id(line.item_id)
            if item is None:
                raise NotFoundError(f"Item {line.item_id} not found")
            source = original.get(line.item_id)
            if source is None:
                raise ValidationError(f"{item.name} was not on the original bill")
            returnable = source.quantity - already_returned.get(line.item_id, 0)
            if line.quantity > returnable:
                raise ValidationError(
                    f"Return quantity exceeds bill quantity for {item.name} "
                    f"({returnable} returnable)"
                )
            price = line.unit_price if line.unit_price is not None else source.unit_price
            if payload.note_type == NoteType.DEBIT and item.stock_quantity < line.quantity:
                raise ConflictError(f"Insufficient stock to return {item.name}")
            resolved.append((item, line.quantity, to_money(price), source.gst_rate))

        subtotal = to_money(sum((price * qty for _, qty, price, _ in resolved), Decimal("0")))
        gst = compute_gst(
            [(price * qty, rate) for _, qty, price, rate in resolved],
            party_state_code=party.state_code if party else "07",
            business_state_code=SettingsService(self.db).business_state_code(),
        )
        total = to_money(subtotal + gst.total_tax)
        if total > entry.balance_due:
            raise ValidationError(
                "Note value exceeds the bill balance due; record a refund for paid bills"
            )

        note = CreditDebitNote(
            note_type=payload.note_type,
            entry_id=entry.id,
            party_id=entry.party_id,
            note_date=payload.note_date,
            note_number=payload.note_number,
            reason=payload.reason,
            subtotal=subtotal,
            cgst_amount=gst.cgst,
            sgst_amount=gst.sgst,
            igst_amount=gst.igst,
            total_amount=total,
            created_by_user_id=actor.id if actor else None,
        )
        for item, quantity, price, rate in resolved:
            note.lines.append(
                NoteLine(
                    item_id=item.id,
                    quantity=quantity,
                    unit_price=price,
                    gst_rate=rate,
                    line_total=to_money(price * quantity),
                )
            )
            # Credit note: goods come back. Debit note: goods go back out.
            if payload.note_type == NoteType.CREDIT:
                item.stock_quantity += quantity
            else:
                item.stock_quantity -= quantity
        # Applying the note value against the bill reduces what is due.
        entry.amount_paid = to_money(entry.amount_paid + total)
        self.db.add(note)
        self.db.flush()
        record_audit(
            self.db,
            actor,
            AuditAction.CREATED,
            AuditEntity.NOTE,
            note.id,
            f"{payload.note_type.value.title()} note created against bill "
            f"{entry.invoice_number or entry.id}, total {total}",
        )
        self.db.commit()
        return self.get_note(note.id)

    def get_note(self, note_id: int) -> CreditDebitNote:
        """Fetch one note with lines or raise."""
        note = self.db.scalar(
            select(CreditDebitNote)
            .options(selectinload(CreditDebitNote.lines))
            .where(CreditDebitNote.id == note_id)
        )
        if note is None:
            raise NotFoundError(f"Note {note_id} not found")
        return note

    def list_notes(
        self, note_type: NoteType | None, skip: int, limit: int
    ) -> list[CreditDebitNote]:
        """List notes, newest first, optionally by type."""
        stmt = (
            select(CreditDebitNote)
            .options(selectinload(CreditDebitNote.lines))
            .order_by(CreditDebitNote.note_date.desc(), CreditDebitNote.id.desc())
            .offset(skip)
            .limit(limit)
        )
        if note_type is not None:
            stmt = stmt.where(CreditDebitNote.note_type == note_type)
        return list(self.db.scalars(stmt))

    # --- Product labels ---------------------------------------------------------
    def product_labels(self, item_ids: list[int] | None) -> list[ProductLabel]:
        """Label data (SKU barcode value, name, price) for a print sheet."""
        stmt = select(Item).order_by(Item.name)
        if item_ids:
            stmt = stmt.where(Item.id.in_(item_ids))
        return [
            ProductLabel(
                item_id=item.id,
                sku=item.sku,
                name=item.name,
                category=item.category,
                sale_price=to_money(item.sale_price),
                unit=item.unit,
                barcode_value=item.sku,
            )
            for item in self.db.scalars(stmt)
        ]

    # --- Daily closing ------------------------------------------------------------
    def daily_closing(self, closing_date: date) -> DailyClosingReport:
        """End-of-day summary: bills, money movement by mode, net cash."""

        def entry_totals(entry_type: EntryType) -> tuple[int, Decimal]:
            row = self.db.execute(
                select(
                    func.count(LedgerEntry.id), func.coalesce(func.sum(LedgerEntry.total_amount), 0)
                ).where(
                    LedgerEntry.entry_type == entry_type,
                    LedgerEntry.entry_date == closing_date,
                )
            ).one()
            return int(row[0] or 0), to_money(Decimal(row[1] or 0))

        sales_count, sales_total = entry_totals(EntryType.SALE)
        purchases_count, purchases_total = entry_totals(EntryType.PURCHASE)

        payments = list(
            self.db.scalars(select(Payment).where(Payment.payment_date == closing_date))
        )
        expenses = list(
            self.db.scalars(select(Expense).where(Expense.expense_date == closing_date))
        )
        notes = list(
            self.db.scalars(
                select(CreditDebitNote).where(CreditDebitNote.note_date == closing_date)
            )
        )
        receipts = to_money(
            sum((p.amount for p in payments if p.direction == PaymentDirection.RECEIPT), ZERO_MONEY)
        )
        paid_out = to_money(
            sum((p.amount for p in payments if p.direction == PaymentDirection.PAYMENT), ZERO_MONEY)
        )
        expenses_total = to_money(sum((e.amount for e in expenses), ZERO_MONEY))

        by_mode: list[CashModeSummary] = []
        for mode in PaymentMode:
            money_in = to_money(
                sum(
                    (
                        p.amount
                        for p in payments
                        if p.mode == mode and p.direction == PaymentDirection.RECEIPT
                    ),
                    ZERO_MONEY,
                )
            )
            money_out = to_money(
                sum(
                    (
                        p.amount
                        for p in payments
                        if p.mode == mode and p.direction == PaymentDirection.PAYMENT
                    ),
                    ZERO_MONEY,
                )
            ) + to_money(sum((e.amount for e in expenses if e.payment_mode == mode), ZERO_MONEY))
            if money_in or money_out:
                by_mode.append(
                    CashModeSummary(
                        mode=mode.value,
                        money_in=money_in,
                        money_out=to_money(money_out),
                        net=to_money(money_in - money_out),
                    )
                )
        cash = next((m for m in by_mode if m.mode == PaymentMode.CASH.value), None)
        return DailyClosingReport(
            closing_date=closing_date,
            sales_count=sales_count,
            sales_total=sales_total,
            purchases_count=purchases_count,
            purchases_total=purchases_total,
            receipts_total=receipts,
            payments_total=paid_out,
            expenses_total=expenses_total,
            credit_notes_total=to_money(
                sum((n.total_amount for n in notes if n.note_type == NoteType.CREDIT), ZERO_MONEY)
            ),
            debit_notes_total=to_money(
                sum((n.total_amount for n in notes if n.note_type == NoteType.DEBIT), ZERO_MONEY)
            ),
            cash_in=cash.money_in if cash else ZERO_MONEY,
            cash_out=cash.money_out if cash else ZERO_MONEY,
            net_cash=cash.net if cash else ZERO_MONEY,
            by_mode=by_mode,
        )
