"""Global search endpoint."""

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_search_service
from app.schemas.search import GlobalSearchResult
from app.services.search_service import SearchService

router = APIRouter()


@router.get("", response_model=GlobalSearchResult)
def global_search(
    q: str = Query(default="", max_length=100),
    service: SearchService = Depends(get_search_service),
) -> GlobalSearchResult:
    """Search parties, products, invoices and expenses in one call."""
    return service.search(q)
