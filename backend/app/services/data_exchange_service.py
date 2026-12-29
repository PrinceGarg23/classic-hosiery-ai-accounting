"""CSV export/import for parties, items and ledger entries.

Export is a faithful snapshot (entries are line-level rows). Import is
idempotent where a natural key exists: parties by GSTIN (else name),
items by SKU, entries by invoice number + party + date + type. Rows that
fail validation are reported, never silently dropped; valid rows import.
Entry import goes through ``EntryService`` so GST and stock rules apply
exactly as if the bill were typed in the UI.
"""

import csv
import io
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.constants import (
    ENTRY_CSV_FIELDS,
    ITEM_CSV_FIELDS,
    MAX_CSV_IMPORT_ROWS,
    PARTY_CSV_FIELDS,
    EntryType,
)
from app.core.exceptions import DomainError, ValidationError
from app.models.entry import LedgerEntry
from app.models.item import Item
from app.models.party import Party
from app.schemas.entry import EntryCreate, EntryLineCreate
from app.schemas.item import ItemCreate
from app.schemas.party import PartyCreate
from app.services.entry_service import EntryService
from app.services.item_service import ItemService
from app.services.party_service import PartyService


class ImportResult(BaseModel):
    """Outcome of a CSV import: counts plus per-row errors."""

    created: int = 0
    skipped: int = 0
    errors: list[str] = []


def _write_csv(fields: list[str], rows: list[dict[str, object]]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def _read_csv(text: str, required: list[str]) -> list[dict[str, str]]:
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    if reader.fieldnames is None:
        raise ValidationError("CSV file is empty or missing a header row.")
    headers = [h.strip() for h in reader.fieldnames if h]
    missing = [f for f in required if f not in headers]
    if missing:
        raise ValidationError(f"CSV is missing required column(s): {', '.join(missing)}")
    rows = [
        {(k or "").strip(): (v or "").strip() for k, v in row.items() if k}
        for row in reader
        if any((v or "").strip() for v in row.values())
    ]
    if len(rows) > MAX_CSV_IMPORT_ROWS:
        raise ValidationError(f"CSV has too many rows (max {MAX_CSV_IMPORT_ROWS}).")
    return rows


def _decimal(value: str, default: str = "0") -> Decimal:
    try:
        return Decimal(value or default)
    except InvalidOperation:
        raise ValueError(f"not a number: {value!r}") from None


class DataExchangeService:
    """Export/import business data as CSV (backup + migration path)."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # --- Export ------------------------------------------------------------
    def export_parties(self) -> str:
        parties = self.db.scalars(select(Party).order_by(Party.id))
        return _write_csv(
            PARTY_CSV_FIELDS,
            [
                {
                    f: getattr(p, f) if not hasattr(getattr(p, f), "value") else getattr(p, f).value
                    for f in PARTY_CSV_FIELDS
                }
                for p in parties
            ],
        )

    def export_items(self) -> str:
        items = self.db.scalars(select(Item).order_by(Item.id))
        return _write_csv(
            ITEM_CSV_FIELDS, [{f: getattr(i, f) for f in ITEM_CSV_FIELDS} for i in items]
        )

    def export_entries(self) -> str:
        entries = self.db.scalars(
            select(LedgerEntry)
            .options(selectinload(LedgerEntry.lines), selectinload(LedgerEntry.party))
            .order_by(LedgerEntry.entry_date, LedgerEntry.id)
        )
        rows: list[dict[str, object]] = []
        for entry in entries:
            for line in entry.lines:
                item = self.db.get(Item, line.item_id)
                rows.append(
                    {
                        "entry_type": entry.entry_type.value,
                        "entry_date": entry.entry_date.isoformat(),
                        "invoice_number": entry.invoice_number or "",
                        "party_name": entry.party.name,
                        "party_gstin": entry.party.gstin or "",
                        "item_sku": item.sku if item else "",
                        "quantity": line.quantity,
                        "unit_price": line.unit_price,
                        "amount_paid": entry.amount_paid,
                        "notes": entry.notes or "",
                    }
                )
        return _write_csv(ENTRY_CSV_FIELDS, rows)

    # --- Import ------------------------------------------------------------
    def import_parties(self, text: str) -> ImportResult:
        rows = _read_csv(text, ["name"])
        result = ImportResult()
        service = PartyService(self.db)
        existing_gstins = {p.gstin for p in self.db.scalars(select(Party)) if p.gstin}
        existing_names = {p.name.lower() for p in self.db.scalars(select(Party))}
        for index, row in enumerate(rows, start=2):
            gstin = row.get("gstin") or None
            if (gstin and gstin.upper() in existing_gstins) or row[
                "name"
            ].lower() in existing_names:
                result.skipped += 1
                continue
            try:
                party = service.create_party(
                    PartyCreate(
                        name=row["name"],
                        party_type=row.get("party_type") or "customer",  # type: ignore[arg-type]
                        gstin=gstin,
                        phone=row.get("phone") or None,
                        city=row.get("city") or None,
                        state_code=row.get("state_code") or "07",
                        address=row.get("address") or None,
                        opening_balance=_decimal(row.get("opening_balance", "")),
                    )
                )
            except (DomainError, ValueError) as exc:
                self.db.rollback()
                result.errors.append(f"Row {index}: {exc}")
                continue
            result.created += 1
            existing_names.add(party.name.lower())
            if party.gstin:
                existing_gstins.add(party.gstin)
        return result

    def import_items(self, text: str) -> ImportResult:
        rows = _read_csv(text, ["sku", "name", "category", "hsn_code"])
        result = ImportResult()
        service = ItemService(self.db)
        existing_skus = {i.sku for i in self.db.scalars(select(Item))}
        for index, row in enumerate(rows, start=2):
            if row["sku"] in existing_skus:
                result.skipped += 1
                continue
            try:
                item = service.create_item(
                    ItemCreate(
                        sku=row["sku"],
                        name=row["name"],
                        category=row["category"],
                        hsn_code=row["hsn_code"],
                        gst_rate=_decimal(row.get("gst_rate", ""), "5"),
                        unit=row.get("unit") or "pair",
                        purchase_price=_decimal(row.get("purchase_price", "")),
                        sale_price=_decimal(row.get("sale_price", "")),
                        stock_quantity=int(row.get("stock_quantity") or 0),
                    )
                )
            except (DomainError, ValueError) as exc:
                self.db.rollback()
                result.errors.append(f"Row {index}: {exc}")
                continue
            result.created += 1
            existing_skus.add(item.sku)
        return result

    def import_entries(self, text: str) -> ImportResult:
        rows = _read_csv(
            text, ["entry_type", "entry_date", "party_name", "item_sku", "quantity", "unit_price"]
        )
        result = ImportResult()
        parties_by_gstin = {p.gstin: p for p in self.db.scalars(select(Party)) if p.gstin}
        parties_by_name = {p.name.lower(): p for p in self.db.scalars(select(Party))}
        items_by_sku = {i.sku: i for i in self.db.scalars(select(Item))}
        existing_keys = {
            (e.entry_type.value, e.entry_date.isoformat(), e.invoice_number or "", e.party_id)
            for e in self.db.scalars(select(LedgerEntry))
        }
        groups: dict[tuple[str, str, str, str], list[tuple[int, dict[str, str]]]] = defaultdict(
            list
        )
        for index, row in enumerate(rows, start=2):
            key = (
                row["entry_type"].lower(),
                row["entry_date"],
                row.get("invoice_number", ""),
                (row.get("party_gstin") or row["party_name"]).lower(),
            )
            groups[key].append((index, row))

        service = EntryService(self.db)
        for (entry_type, entry_date, invoice_number, _), group in groups.items():
            first_row = group[0][1]
            party = parties_by_gstin.get((first_row.get("party_gstin") or "").upper()) or (
                parties_by_name.get(first_row["party_name"].lower())
            )
            if party is None:
                result.errors.append(
                    f"Row {group[0][0]}: party not found: {first_row['party_name']} "
                    "(import parties first)"
                )
                continue
            dedupe_key = (entry_type, entry_date, invoice_number, party.id)
            if invoice_number and dedupe_key in existing_keys:
                result.skipped += 1
                continue
            try:
                lines = []
                for _, row in group:
                    item = items_by_sku.get(row["item_sku"])
                    if item is None:
                        raise ValueError(
                            f"item SKU not found: {row['item_sku']} (import items first)"
                        )
                    lines.append(
                        EntryLineCreate(
                            item_id=item.id,
                            quantity=int(row["quantity"]),
                            unit_price=_decimal(row["unit_price"]),
                        )
                    )
                service.create_entry(
                    EntryCreate(
                        entry_type=EntryType(entry_type),
                        party_id=party.id,
                        entry_date=date.fromisoformat(entry_date),
                        invoice_number=invoice_number or None,
                        amount_paid=_decimal(first_row.get("amount_paid", "")),
                        notes=first_row.get("notes") or None,
                        lines=lines,
                    )
                )
            except (DomainError, ValueError) as exc:
                self.db.rollback()
                result.errors.append(f"Row {group[0][0]}: {exc}")
                continue
            result.created += 1
            existing_keys.add(dedupe_key)
        return result
