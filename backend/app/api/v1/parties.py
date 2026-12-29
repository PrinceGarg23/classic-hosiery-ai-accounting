"""Party endpoints."""

from fastapi import APIRouter, Depends, Response, status

from app.api.deps import get_party_service
from app.core.constants import PartyType
from app.schemas.common import Pagination
from app.schemas.party import PartyCreate, PartyRead, PartyUpdate
from app.services.party_service import PartyService

router = APIRouter()


@router.post("", response_model=PartyRead, status_code=status.HTTP_201_CREATED)
def create_party(
    payload: PartyCreate, service: PartyService = Depends(get_party_service)
) -> PartyRead:
    """Create a customer/supplier party."""
    return service.create_party(payload)  # type: ignore[return-value]


@router.get("", response_model=list[PartyRead])
def list_parties(
    party_type: PartyType | None = None,
    pagination: Pagination = Depends(),
    service: PartyService = Depends(get_party_service),
) -> list[PartyRead]:
    """List parties, optionally filtered by type."""
    return service.list_parties(party_type, pagination.skip, pagination.limit)  # type: ignore[return-value]


@router.get("/{party_id}", response_model=PartyRead)
def get_party(party_id: int, service: PartyService = Depends(get_party_service)) -> PartyRead:
    """Get one party by id."""
    return service.get_party(party_id)  # type: ignore[return-value]


@router.patch("/{party_id}", response_model=PartyRead)
def update_party(
    party_id: int,
    payload: PartyUpdate,
    service: PartyService = Depends(get_party_service),
) -> PartyRead:
    """Partially update a party."""
    return service.update_party(party_id, payload)  # type: ignore[return-value]


@router.delete("/{party_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_party(party_id: int, service: PartyService = Depends(get_party_service)) -> Response:
    """Delete a party."""
    service.delete_party(party_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
