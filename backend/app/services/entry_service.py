"""Ledger entry business rules: GST breakup + stock movement, atomically.

Creating a bill is one transaction: validate party/items/stock, compute
GST, write the entry and lines, move stock. Any failure rolls everything
back — the ledger and stock can never disagree.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.constants import (
    AuditAction,
    AuditEntity,
    EntryType,
    PaymentDirection,
    PaymentMode,
)
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.entry import EntryLine, LedgerEntry
from app.models.payment import Payment
from app.models.user import User
from app.repositories.entry_repository import EntryRepository
from app.repositories.item_repository import ItemRepository
from app.repositories.party_repository import PartyRepository
from app.schemas.entry import EntryCreate, EntryUpdate
from app.services.audit_service import record_audit
from app.services.gst_service import compute_gst
from app.services.settings_service import SettingsService
from app.utils.money import to_money


class EntryService:
    """Create bills, list them, and record payments."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.entries = EntryRepository(db)
        self.items = ItemRepository(db)
        self.parties = PartyRepository(db)
        self.settings = get_settings()

    def create_entry(self, payload: EntryCreate, actor: User | None = None) -> LedgerEntry:
        """Create a sale/purchase bill and move stock accordingly."""
        party = self.parties.get_by_id(payload.party_id)
        if party is None:
            raise NotFoundError(f"Party {payload.party_id} not found")

        # Resolve and validate every line before writing anything.
        resolved: list[tuple[object, int, Decimal]] = []
        for line in payload.lines:
            item = self.items.get_by_id(line.item_id)
            if item is None:
                raise NotFoundError(f"Item {line.item_id} not found")
            if payload.entry_type == EntryType.SALE and item.stock_quantity < line.quantity:
                raise ConflictError(
                    f"Insufficient stock for {item.name} ({item.sku}): "
                    f"have {item.stock_quantity}, need {line.quantity}"
                )
            resolved.append((item, line.quantity, line.unit_price))

        subtotal = to_money(
            sum((unit_price * qty for _, qty, unit_price in resolved), Decimal("0"))
        )
        gst = compute_gst(
            [(unit_price * qty, item.gst_rate) for item, qty, unit_price in resolved],  # type: ignore[attr-defined]
            party_state_code=party.state_code,
            business_state_code=SettingsService(self.db).business_state_code(),
        )
        total = to_money(subtotal + gst.total_tax)
        if payload.amount_paid > total:
            raise ValidationError("amount_paid cannot exceed the bill total")

        entry = LedgerEntry(
            entry_type=payload.entry_type,
            party_id=party.id,
            entry_date=payload.entry_date,
            invoice_number=payload.invoice_number,
            subtotal=subtotal,
            cgst_amount=gst.cgst,
            sgst_amount=gst.sgst,
            igst_amount=gst.igst,
            total_amount=total,
            amount_paid=to_money(payload.amount_paid),
            notes=payload.notes,
        )
        for item, quantity, unit_price in resolved:
            entry.lines.append(
                EntryLine(
                    item_id=item.id,  # type: ignore[attr-defined]
                    quantity=quantity,
                    unit_price=to_money(unit_price),
                    gst_rate=item.gst_rate,  # type: ignore[attr-defined]
                    line_total=to_money(unit_price * quantity),
                )
            )
            # Stock moves only here: sale out, purchase in.
            if payload.entry_type == EntryType.SALE:
                item.stock_quantity -= quantity  # type: ignore[attr-defined]
            else:
                item.stock_quantity += quantity  # type: ignore[attr-defined]

        self.entries.add(entry)
        if entry.amount_paid > 0:
            self.db.add(
                Payment(
                    entry_id=entry.id,
                    party_id=party.id,
                    direction=(
                        PaymentDirection.RECEIPT
                        if payload.entry_type == EntryType.SALE
                        else PaymentDirection.PAYMENT
                    ),
                    payment_date=payload.payment_date or payload.entry_date,
                    amount=entry.amount_paid,
                    mode=payload.payment_mode,
                    reference=payload.payment_reference,
                    created_by_user_id=actor.id if actor else None,
                )
            )
        record_audit(
            self.db,
            actor,
            AuditAction.CREATED,
            AuditEntity.ENTRY,
            entry.id,
            f"{entry.entry_type.value.title()} bill created: "
            f"{entry.invoice_number or entry.id} for {party.name}, total {total}",
        )
        self.db.commit()
        return self.get_entry(entry.id)

    def get_entry(self, entry_id: int) -> LedgerEntry:
        """Fetch one bill with lines or raise ``NotFoundError``."""
        entry = self.entries.get_with_lines(entry_id)
        if entry is None:
            raise NotFoundError(f"Entry {entry_id} not found")
        return entry

    def list_entries(
        self, entry_type: EntryType | None, skip: int, limit: int, **filters
    ) -> list[LedgerEntry]:  # noqa: ANN003
        """List bills, newest first, with optional search/filters."""
        if (
            filters.get("date_from")
            and filters.get("date_to")
            and filters["date_to"] < filters["date_from"]
        ):
            raise ValidationError("date_to must be on or after date_from")
        return self.entries.list_entries(entry_type, skip, limit, **filters)

    def update_entry(
        self, entry_id: int, payload: EntryUpdate, actor: User | None = None
    ) -> LedgerEntry:
        """Edit invoice number / notes only (see EntryUpdate)."""
        entry = self.get_entry(entry_id)
        data = payload.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(entry, field, value)
        record_audit(
            self.db,
            actor,
            AuditAction.UPDATED,
            AuditEntity.ENTRY,
            entry.id,
            f"Bill updated: {entry.invoice_number or entry.id}",
        )
        self.db.commit()
        return self.get_entry(entry_id)

    def delete_entry(self, entry_id: int, actor: User | None = None) -> None:
        """Delete a bill and reverse its stock movement atomically."""
        entry = self.get_entry(entry_id)
        for line in entry.lines:
            item = self.items.get_by_id(line.item_id)
            if item is None:
                continue
            if entry.entry_type == EntryType.SALE:
                item.stock_quantity += line.quantity
            else:
                if item.stock_quantity < line.quantity:
                    raise ConflictError(f"Cannot delete: {item.name} stock already sold onward")
                item.stock_quantity -= line.quantity
        record_audit(
            self.db,
            actor,
            AuditAction.DELETED,
            AuditEntity.ENTRY,
            entry.id,
            f"Bill deleted: {entry.invoice_number or entry.id}, total {entry.total_amount}",
        )
        self.db.delete(entry)
        self.db.commit()

    def record_payment(
        self,
        entry_id: int,
        amount: Decimal,
        actor: User | None = None,
        mode: PaymentMode = PaymentMode.CASH,
        payment_date: date | None = None,
        reference: str | None = None,
        notes: str | None = None,
    ) -> LedgerEntry:
        """Record a payment against a bill; overpayment is rejected."""
        entry = self.get_entry(entry_id)
        if amount > entry.balance_due:
            raise ValidationError(f"Payment {amount} exceeds balance due {entry.balance_due}")
        entry.amount_paid = to_money(entry.amount_paid + amount)
        self.db.add(
            Payment(
                entry_id=entry.id,
                party_id=entry.party_id,
                direction=(
                    PaymentDirection.RECEIPT
                    if entry.entry_type == EntryType.SALE
                    else PaymentDirection.PAYMENT
                ),
                payment_date=payment_date or date.today(),
                amount=to_money(amount),
                mode=mode,
                reference=reference,
                notes=notes,
                created_by_user_id=actor.id if actor else None,
            )
        )
        record_audit(
            self.db,
            actor,
            AuditAction.PAYMENT,
            AuditEntity.ENTRY,
            entry.id,
            f"Payment recorded on bill {entry.invoice_number or entry.id}: {amount}",
        )
        self.db.commit()
        return self.get_entry(entry_id)
