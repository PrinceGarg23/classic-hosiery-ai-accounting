"""Natural-language assistant endpoint."""

from fastapi import APIRouter, Depends

from app.api.deps import get_assistant_service
from app.schemas.assistant import AssistantAnswer, AssistantQuery
from app.services.assistant_service import AssistantService

router = APIRouter()


@router.post("/query", response_model=AssistantAnswer)
def assistant_query(
    payload: AssistantQuery,
    service: AssistantService = Depends(get_assistant_service),
) -> AssistantAnswer:
    """Answer a plain-language (English/Hinglish) shop question."""
    return service.answer(payload.question)
