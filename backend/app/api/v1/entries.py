"""Ledger entry (bill) endpoints."""

from datetime import date

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.deps import get_current_user, get_entry_service, get_invoice_service
from app.core.constants import EntryType, PaymentStatus
from app.models.user import User
from app.schemas.common import Pagination
from app.schemas.entry import EntryCreate, EntryRead, EntryUpdate, InvoiceShare, PaymentCreate
from app.services.entry_service import EntryService
from app.services.invoice_service import InvoiceService

router = APIRouter()


@router.post("", response_model=EntryRead, status_code=status.HTTP_201_CREATED)
def create_entry(
    payload: EntryCreate,
    user: User = Depends(get_current_user),
    service: EntryService = Depends(get_entry_service),
) -> EntryRead:
    """Create a sale/purchase bill; GST and stock are handled atomically."""
    return service.create_entry(payload, actor=user)  # type: ignore[return-value]


@router.get("", response_model=list[EntryRead])
def list_entries(
    entry_type: EntryType | None = None,
    search: str | None = Query(default=None, max_length=100),
    date_from: date | None = None,
    date_to: date | None = None,
    status_filter: PaymentStatus | None = Query(default=None, alias="status"),
    party_id: int | None = None,
    pagination: Pagination = Depends(),
    service: EntryService = Depends(get_entry_service),
) -> list[EntryRead]:
    """List bills, newest first, with search and filters."""
    return service.list_entries(  # type: ignore[return-value]
        entry_type,
        pagination.skip,
        pagination.limit,
        search=search,
        date_from=date_from,
        date_to=date_to,
        status=status_filter,
        party_id=party_id,
    )


@router.get("/{entry_id}", response_model=EntryRead)
def get_entry(entry_id: int, service: EntryService = Depends(get_entry_service)) -> EntryRead:
    """Get one bill with its lines."""
    return service.get_entry(entry_id)  # type: ignore[return-value]


@router.patch("/{entry_id}", response_model=EntryRead)
def update_entry(
    entry_id: int,
    payload: EntryUpdate,
    user: User = Depends(get_current_user),
    service: EntryService = Depends(get_entry_service),
) -> EntryRead:
    """Edit invoice number / notes (amounts stay immutable)."""
    return service.update_entry(entry_id, payload, actor=user)  # type: ignore[return-value]


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(
    entry_id: int,
    user: User = Depends(get_current_user),
    service: EntryService = Depends(get_entry_service),
) -> Response:
    """Delete a bill; stock movement is reversed."""
    service.delete_entry(entry_id, actor=user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{entry_id}/payments", response_model=EntryRead)
def record_payment(
    entry_id: int,
    payload: PaymentCreate,
    user: User = Depends(get_current_user),
    service: EntryService = Depends(get_entry_service),
) -> EntryRead:
    """Record a payment against a bill."""
    return service.record_payment(  # type: ignore[return-value]
        entry_id,
        payload.amount,
        actor=user,
        mode=payload.mode,
        payment_date=payload.payment_date,
        reference=payload.reference,
        notes=payload.notes,
    )


@router.get("/{entry_id}/invoice.pdf")
def download_invoice(
    entry_id: int, service: InvoiceService = Depends(get_invoice_service)
) -> Response:
    """Download the GST tax invoice for this bill as a PDF."""
    pdf_bytes, filename = service.invoice_pdf(entry_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{entry_id}/share", response_model=InvoiceShare)
def share_invoice(
    entry_id: int, service: InvoiceService = Depends(get_invoice_service)
) -> InvoiceShare:
    """WhatsApp share link + message for this invoice."""
    return service.whatsapp_share(entry_id)
