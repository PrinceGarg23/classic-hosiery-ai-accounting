"""Report endpoints: GST summary, party ledger ageing, sales by item."""

from datetime import date

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_report_service
from app.core.constants import EntryType
from app.schemas.report import GstSummary, PartyLedgerReport, SalesByItemReport
from app.services.report_service import ReportService
from app.utils.dates import month_start

router = APIRouter()


@router.get("/gst-summary", response_model=GstSummary)
def gst_summary(
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    service: ReportService = Depends(get_report_service),
) -> GstSummary:
    """Monthly GST summary; defaults to the current month."""
    today = date.today()
    return service.gst_summary(year or today.year, month or today.month)


@router.get("/party-ledger", response_model=PartyLedgerReport)
def party_ledger(
    entry_type: EntryType = EntryType.SALE,
    as_of: date | None = None,
    service: ReportService = Depends(get_report_service),
) -> PartyLedgerReport:
    """Receivables ageing per party (sale) or supplier dues ageing (purchase)."""
    return service.party_ledger(entry_type, as_of)


@router.get("/sales-by-item", response_model=SalesByItemReport)
def sales_by_item(
    start_date: date | None = None,
    end_date: date | None = None,
    service: ReportService = Depends(get_report_service),
) -> SalesByItemReport:
    """Item-wise sales; defaults to the current month to date."""
    return service.sales_by_item(start_date or month_start(), end_date or date.today())
