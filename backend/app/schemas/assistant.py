"""Assistant query/response schemas."""

from typing import Any

from pydantic import BaseModel, Field

from app.core.constants import LLM_PROVIDER_RULE_BASED, AssistantIntent


class AssistantQuery(BaseModel):
    """A plain-language question (English or Hinglish)."""

    question: str = Field(min_length=1, max_length=500)


class AssistantAnswer(BaseModel):
    """Answer grounded in structured data, with the raw numbers attached."""

    intent: AssistantIntent
    answer: str
    data: dict[str, Any]
    provider: str = LLM_PROVIDER_RULE_BASED
