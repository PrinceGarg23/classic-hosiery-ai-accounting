"""Report endpoints: GST summary, party ledger ageing, sales by item."""

from datetime import date

from fastapi import APIRouter, Depends, Query, Response

from app.api.deps import get_inventory_service, get_invoice_service, get_report_service
from app.core.constants import CSV_MEDIA_TYPE, EntryType
from app.schemas.inventory import DailyClosingReport
from app.schemas.report import (
    Gstr1Report,
    Gstr3bReport,
    GstSummary,
    OutstandingReminder,
    PartyLedgerReport,
    PartyStatement,
    ProfitReport,
    SalesByItemReport,
)
from app.services.inventory_service import InventoryService
from app.services.invoice_service import InvoiceService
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


@router.get("/gstr1", response_model=Gstr1Report)
def gstr1(
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    service: ReportService = Depends(get_report_service),
) -> Gstr1Report:
    """GSTR-1 style outward supplies register for a month."""
    today = date.today()
    return service.gstr1(year or today.year, month or today.month)


@router.get("/gstr1.csv")
def gstr1_csv(
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    service: ReportService = Depends(get_report_service),
) -> Response:
    """Download the GSTR-1 register as CSV."""
    today = date.today()
    y, m = year or today.year, month or today.month
    return Response(
        content=service.gstr1_csv(y, m),
        media_type=CSV_MEDIA_TYPE,
        headers={"Content-Disposition": f'attachment; filename="gstr1-{y}-{m:02d}.csv"'},
    )


@router.get("/gstr3b", response_model=Gstr3bReport)
def gstr3b(
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    service: ReportService = Depends(get_report_service),
) -> Gstr3bReport:
    """GSTR-3B style summary: output tax, ITC, net payable."""
    today = date.today()
    return service.gstr3b(year or today.year, month or today.month)


@router.get("/gstr3b.csv")
def gstr3b_csv(
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    service: ReportService = Depends(get_report_service),
) -> Response:
    """Download the GSTR-3B summary as CSV."""
    today = date.today()
    y, m = year or today.year, month or today.month
    return Response(
        content=service.gstr3b_csv(y, m),
        media_type=CSV_MEDIA_TYPE,
        headers={"Content-Disposition": f'attachment; filename="gstr3b-{y}-{m:02d}.csv"'},
    )


@router.get("/profit", response_model=ProfitReport)
def profit(
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    service: ReportService = Depends(get_report_service),
) -> ProfitReport:
    """Monthly profit estimate: sales - COGS - expenses."""
    today = date.today()
    return service.profit(year or today.year, month or today.month)


@router.get("/daily-closing", response_model=DailyClosingReport)
def daily_closing(
    closing_date: date | None = None,
    service: InventoryService = Depends(get_inventory_service),
) -> DailyClosingReport:
    """Daily closing report with cash summary; defaults to today."""
    return service.daily_closing(closing_date or date.today())


@router.get("/party-statement/{party_id}", response_model=PartyStatement)
def party_statement(
    party_id: int,
    service: ReportService = Depends(get_report_service),
) -> PartyStatement:
    """Party statement with running balance."""
    return service.party_statement(party_id)


@router.get("/party-statement/{party_id}/statement.pdf")
def party_statement_pdf(
    party_id: int,
    service: InvoiceService = Depends(get_invoice_service),
) -> Response:
    """Download the party statement as a print-ready PDF."""
    pdf_bytes, filename = service.statement_pdf(party_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/party-statement/{party_id}/reminder", response_model=OutstandingReminder)
def outstanding_reminder(
    party_id: int,
    service: ReportService = Depends(get_report_service),
) -> OutstandingReminder:
    """WhatsApp outstanding-balance reminder link for a party."""
    return service.outstanding_reminder(party_id)
