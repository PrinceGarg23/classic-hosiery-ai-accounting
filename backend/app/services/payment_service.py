"""Payments ledger: every receipt/payment movement, filterable."""

from datetime import date

from sqlalchemy.orm import Session

from app.core.constants import ZERO_MONEY, PaymentDirection, PaymentMode
from app.core.exceptions import ValidationError
from app.repositories.payment_repository import PaymentRepository
from app.schemas.payment import PaymentLedger, PaymentRead
from app.utils.money import to_money


class PaymentService:
    """Read the payments ledger with money-in/out totals."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.payments = PaymentRepository(db)

    def ledger(
        self,
        skip: int,
        limit: int,
        party_id: int | None = None,
        direction: PaymentDirection | None = None,
        mode: PaymentMode | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> PaymentLedger:
        """Filtered ledger rows plus receipt/payment totals for the page."""
        if date_from and date_to and date_to < date_from:
            raise ValidationError("date_to must be on or after date_from")
        rows = self.payments.list_payments(
            skip,
            limit,
            party_id=party_id,
            direction=direction,
            mode=mode,
            date_from=date_from,
            date_to=date_to,
        )
        read_rows = [
            PaymentRead(
                id=row.id,
                entry_id=row.entry_id,
                party_id=row.party_id,
                party_name=row.party.name if row.party else "",
                entry_type=row.entry.entry_type.value if row.entry else "",
                invoice_number=row.entry.invoice_number if row.entry else None,
                direction=row.direction,
                payment_date=row.payment_date,
                amount=to_money(row.amount),
                mode=row.mode,
                reference=row.reference,
                notes=row.notes,
            )
            for row in rows
        ]
        receipts = sum(
            (r.amount for r in read_rows if r.direction == PaymentDirection.RECEIPT),
            ZERO_MONEY,
        )
        payments = sum(
            (r.amount for r in read_rows if r.direction == PaymentDirection.PAYMENT),
            ZERO_MONEY,
        )
        return PaymentLedger(
            total_receipts=to_money(receipts),
            total_payments=to_money(payments),
            net_movement=to_money(receipts - payments),
            rows=read_rows,
        )
