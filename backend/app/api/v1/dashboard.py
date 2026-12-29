"""Dashboard endpoint."""

from datetime import date

from fastapi import APIRouter, Depends

from app.api.deps import get_dashboard_service
from app.core.exceptions import ValidationError
from app.schemas.dashboard import DashboardSummary
from app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(
    date_from: date | None = None,
    date_to: date | None = None,
    service: DashboardService = Depends(get_dashboard_service),
) -> DashboardSummary:
    """Headline numbers; optional date range adds sales/purchases in range."""
    if date_from and date_to and date_to < date_from:
        raise ValidationError("date_to must be on or after date_from")
    return service.summary(date_from=date_from, date_to=date_to)
