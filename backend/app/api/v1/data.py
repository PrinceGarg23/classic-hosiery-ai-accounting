"""CSV data exchange endpoints: export (download) and import (upload).

Import accepts the raw CSV text as the request body (``text/csv``) so the
frontend can read a chosen file and post it without multipart handling.
Import is restricted to admins; export requires any signed-in user.
"""

from fastapi import APIRouter, Depends, Request, Response

from app.api.deps import get_current_user, get_data_exchange_service, require_roles
from app.core.constants import CSV_MEDIA_TYPE, MAX_CSV_IMPORT_BYTES, UserRole
from app.core.exceptions import ValidationError
from app.services.data_exchange_service import DataExchangeService, ImportResult

router = APIRouter()
admin_only = [Depends(require_roles(UserRole.ADMIN))]


def _csv_response(content: str, filename: str) -> Response:
    return Response(
        content=content,
        media_type=CSV_MEDIA_TYPE,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


async def _csv_body(request: Request) -> str:
    body = await request.body()
    if len(body) > MAX_CSV_IMPORT_BYTES:
        raise ValidationError("CSV file is too large (max 2 MB).")
    try:
        return body.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValidationError("CSV file must be UTF-8 encoded.") from None


@router.get("/export/parties.csv", dependencies=[Depends(get_current_user)])
def export_parties(service: DataExchangeService = Depends(get_data_exchange_service)) -> Response:
    """Download all parties as CSV."""
    return _csv_response(service.export_parties(), "parties.csv")


@router.get("/export/items.csv", dependencies=[Depends(get_current_user)])
def export_items(service: DataExchangeService = Depends(get_data_exchange_service)) -> Response:
    """Download all products as CSV."""
    return _csv_response(service.export_items(), "items.csv")


@router.get("/export/entries.csv", dependencies=[Depends(get_current_user)])
def export_entries(service: DataExchangeService = Depends(get_data_exchange_service)) -> Response:
    """Download all invoices (line-level) as CSV."""
    return _csv_response(service.export_entries(), "entries.csv")


@router.post("/import/parties", response_model=ImportResult, dependencies=admin_only)
async def import_parties(
    request: Request, service: DataExchangeService = Depends(get_data_exchange_service)
) -> ImportResult:
    """Import parties from CSV text; duplicates are skipped."""
    return service.import_parties(await _csv_body(request))


@router.post("/import/items", response_model=ImportResult, dependencies=admin_only)
async def import_items(
    request: Request, service: DataExchangeService = Depends(get_data_exchange_service)
) -> ImportResult:
    """Import products from CSV text; duplicate SKUs are skipped."""
    return service.import_items(await _csv_body(request))


@router.post("/import/entries", response_model=ImportResult, dependencies=admin_only)
async def import_entries(
    request: Request, service: DataExchangeService = Depends(get_data_exchange_service)
) -> ImportResult:
    """Import invoices from line-level CSV text (parties/items must exist)."""
    return service.import_entries(await _csv_body(request))
