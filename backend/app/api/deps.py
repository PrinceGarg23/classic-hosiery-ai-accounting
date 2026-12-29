"""Shared FastAPI dependencies (service factories)."""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.assistant_service import AssistantService
from app.services.dashboard_service import DashboardService
from app.services.entry_service import EntryService
from app.services.item_service import ItemService
from app.services.party_service import PartyService


def get_party_service(db: Session = Depends(get_db)) -> PartyService:
    """Party service bound to the request session."""
    return PartyService(db)


def get_item_service(db: Session = Depends(get_db)) -> ItemService:
    """Item service bound to the request session."""
    return ItemService(db)


def get_entry_service(db: Session = Depends(get_db)) -> EntryService:
    """Entry service bound to the request session."""
    return EntryService(db)


def get_dashboard_service(db: Session = Depends(get_db)) -> DashboardService:
    """Dashboard service bound to the request session."""
    return DashboardService(db)


def get_assistant_service(db: Session = Depends(get_db)) -> AssistantService:
    """Assistant service bound to the request session."""
    return AssistantService(db)
