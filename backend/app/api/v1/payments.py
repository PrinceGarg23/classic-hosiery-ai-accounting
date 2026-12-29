"""Payments ledger endpoint (receipts and payments)."""

from datetime import date

from fastapi import APIRouter, Depends

from app.api.deps import get_payment_service
from app.core.constants import PaymentDirection, PaymentMode
from app.schemas.common import Pagination
from app.schemas.payment import PaymentLedger
from app.services.payment_service import PaymentService

router = APIRouter()


@router.get("", response_model=PaymentLedger)
def list_payments(
    party_id: int | None = None,
    direction: PaymentDirection | None = None,
    mode: PaymentMode | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    pagination: Pagination = Depends(),
    service: PaymentService = Depends(get_payment_service),
) -> PaymentLedger:
    """All receipts/payments, filterable by party, date and mode."""
    return service.ledger(
        pagination.skip,
        pagination.limit,
        party_id=party_id,
        direction=direction,
        mode=mode,
        date_from=date_from,
        date_to=date_to,
    )
