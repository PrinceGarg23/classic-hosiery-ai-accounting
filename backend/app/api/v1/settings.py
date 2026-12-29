"""Business settings + demo reset endpoints."""

from fastapi import APIRouter, Depends

from app.api.deps import get_demo_service, get_settings_service, require_admin
from app.models.user import User
from app.schemas.settings import DemoResetResult, SettingsRead, SettingsUpdate
from app.services.demo_service import DemoService
from app.services.settings_service import SettingsService

router = APIRouter()


@router.get("", response_model=SettingsRead)
def get_settings(service: SettingsService = Depends(get_settings_service)) -> SettingsRead:
    """Business profile printed on invoices (any signed-in user)."""
    return service.get_or_create()  # type: ignore[return-value]


@router.patch("", response_model=SettingsRead)
def update_settings(
    payload: SettingsUpdate,
    user: User = Depends(require_admin),
    service: SettingsService = Depends(get_settings_service),
) -> SettingsRead:
    """Update the business profile / demo mode (admin only)."""
    return service.update(payload, actor=user)  # type: ignore[return-value]


@router.post("/demo/reset", response_model=DemoResetResult)
def reset_demo(
    user: User = Depends(require_admin),
    service: DemoService = Depends(get_demo_service),
) -> DemoResetResult:
    """Clear and reseed demo data (admin only, demo mode must be on)."""
    return service.reset_demo_data(actor=user)
