"""Shared FastAPI dependencies (service factories + auth guards)."""

from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.constants import UserRole
from app.core.database import get_db
from app.models.user import User
from app.services.assistant_service import AssistantService
from app.services.audit_service import AuditService
from app.services.auth_service import AuthService
from app.services.dashboard_service import DashboardService
from app.services.data_exchange_service import DataExchangeService
from app.services.demo_service import DemoService
from app.services.entry_service import EntryService
from app.services.expense_service import ExpenseService
from app.services.inventory_service import InventoryService
from app.services.invoice_service import InvoiceService
from app.services.item_service import ItemService
from app.services.party_service import PartyService
from app.services.payment_service import PaymentService
from app.services.report_service import ReportService
from app.services.search_service import SearchService
from app.services.settings_service import SettingsService


def get_party_service(db: Session = Depends(get_db)) -> PartyService:
    """Party service bound to the request session."""
    return PartyService(db)


def get_item_service(db: Session = Depends(get_db)) -> ItemService:
    """Item service bound to the request session."""
    return ItemService(db)


def get_entry_service(db: Session = Depends(get_db)) -> EntryService:
    """Entry service bound to the request session."""
    return EntryService(db)


def get_invoice_service(db: Session = Depends(get_db)) -> InvoiceService:
    """Invoice PDF service bound to the request session."""
    return InvoiceService(db)


def get_dashboard_service(db: Session = Depends(get_db)) -> DashboardService:
    """Dashboard service bound to the request session."""
    return DashboardService(db)


def get_assistant_service(db: Session = Depends(get_db)) -> AssistantService:
    """Assistant service bound to the request session."""
    return AssistantService(db)


def get_report_service(db: Session = Depends(get_db)) -> ReportService:
    """Report service bound to the request session."""
    return ReportService(db)


def get_data_exchange_service(db: Session = Depends(get_db)) -> DataExchangeService:
    """CSV export/import service bound to the request session."""
    return DataExchangeService(db)


def get_settings_service(db: Session = Depends(get_db)) -> SettingsService:
    """Business settings service bound to the request session."""
    return SettingsService(db)


def get_audit_service(db: Session = Depends(get_db)) -> AuditService:
    """Audit trail service bound to the request session."""
    return AuditService(db)


def get_demo_service(db: Session = Depends(get_db)) -> DemoService:
    """Demo reset service bound to the request session."""
    return DemoService(db)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """Auth service bound to the request session."""
    return AuthService(db)


_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    service: AuthService = Depends(get_auth_service),
) -> User:
    """Require a valid bearer JWT; 401 otherwise."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return service.user_from_token(credentials.credentials)


def require_roles(*roles: UserRole) -> Callable[..., User]:
    """Dependency factory: current user must hold one of ``roles``."""

    def guard(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your role cannot perform this action.",
            )
        return user

    return guard


require_admin = require_roles(UserRole.ADMIN)
"""Shared admin guard (singleton so routes avoid call-in-default)."""


def get_expense_service(db: Session = Depends(get_db)) -> ExpenseService:
    """Expense service bound to the request session."""
    return ExpenseService(db)


def get_payment_service(db: Session = Depends(get_db)) -> PaymentService:
    """Payments ledger service bound to the request session."""
    return PaymentService(db)


def get_inventory_service(db: Session = Depends(get_db)) -> InventoryService:
    """Purchase orders / notes / labels / daily closing service."""
    return InventoryService(db)


def get_search_service(db: Session = Depends(get_db)) -> SearchService:
    """Global search service bound to the request session."""
    return SearchService(db)
