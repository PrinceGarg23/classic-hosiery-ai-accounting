"""LLM provider abstraction for the assistant.

The assistant never talks to a vendor SDK directly. A provider only
classifies a question into an intent; every number in the answer still
comes from structured database queries in ``AssistantService``.

- No API key configured -> ``RuleBasedProvider`` (Phase 1 keywords),
  zero network calls, works offline and in tests.
- ``LLM_PROVIDER=openai_compatible`` + ``LLM_API_KEY`` set ->
  ``OpenAICompatibleProvider`` calls any OpenAI-style chat endpoint
  (OpenAI, Groq, Together, local Ollama shim, ...) via stdlib HTTP.
  Any failure falls back to rule-based instead of erroring the request.

Keys come from environment variables only — never from code.
"""

import json
import logging
import urllib.error
import urllib.request
from typing import Protocol

from app.core.config import Settings, get_settings
from app.core.constants import (
    LLM_PROVIDER_OPENAI_COMPATIBLE,
    LLM_PROVIDER_RULE_BASED,
    LLM_TIMEOUT_SECONDS,
    AssistantIntent,
)

logger = logging.getLogger(__name__)

_INTENT_KEYWORDS: list[tuple[AssistantIntent, tuple[str, ...]]] = [
    (AssistantIntent.GST_PAYABLE, ("gst", "tax payable", "gstr")),
    (AssistantIntent.PROFIT_SUMMARY, ("profit", "munafa", "margin", "earnings")),
    (AssistantIntent.EXPENSES_SUMMARY, ("expense", "expenses", "kharcha", "kharch", "spending")),
    (AssistantIntent.TOP_SELLING_ITEM, ("sabse zyada", "top selling", "best selling", "bika")),
    (AssistantIntent.OUTSTANDING_DUES, ("udhaar", "udhar", "dues", "baaki", "baki", "receivable")),
    (AssistantIntent.LOW_STOCK, ("low stock", "stock kam", "khatam", "reorder")),
    (AssistantIntent.SALES_SUMMARY, ("sale", "sales", "bikri", "aaj kitna", "summary")),
]


class LLMProvider(Protocol):
    """Classifies a plain-language question into an assistant intent."""

    name: str

    def classify_intent(self, question: str) -> AssistantIntent:
        """Return the best-matching intent (HELP when unsure)."""
        ...


class RuleBasedProvider:
    """Deterministic English/Hinglish keyword classifier (offline)."""

    name = LLM_PROVIDER_RULE_BASED

    def classify_intent(self, question: str) -> AssistantIntent:
        text = question.strip().lower()
        for intent, keywords in _INTENT_KEYWORDS:
            if any(keyword in text for keyword in keywords):
                return intent
        return AssistantIntent.HELP


class OpenAICompatibleProvider:
    """Intent classification via an OpenAI-compatible chat endpoint."""

    name = LLM_PROVIDER_OPENAI_COMPATIBLE

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.fallback = RuleBasedProvider()

    def classify_intent(self, question: str) -> AssistantIntent:
        try:
            return self._classify_remote(question)
        except Exception:  # network, auth, malformed reply -> degrade gracefully
            logger.exception("LLM intent classification failed; using rule-based fallback")
            return self.fallback.classify_intent(question)

    def _classify_remote(self, question: str) -> AssistantIntent:
        intents = ", ".join(intent.value for intent in AssistantIntent)
        body = json.dumps(
            {
                "model": self.settings.llm_model,
                "temperature": 0,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Classify the shop owner's question (English or Hinglish) "
                            f"into exactly one intent: {intents}. "
                            "Reply with the intent name only."
                        ),
                    },
                    {"role": "user", "content": question},
                ],
            }
        ).encode()
        request = urllib.request.Request(
            f"{self.settings.llm_base_url.rstrip('/')}/chat/completions",
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.settings.llm_api_key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=LLM_TIMEOUT_SECONDS) as response:
            payload = json.loads(response.read())
        label = payload["choices"][0]["message"]["content"].strip().lower()
        return AssistantIntent(label)  # ValueError on unknown label -> fallback


def get_llm_provider(settings: Settings | None = None) -> LLMProvider:
    """Pick the configured provider; rule-based unless a key is present."""
    settings = settings or get_settings()
    if settings.llm_provider == LLM_PROVIDER_OPENAI_COMPATIBLE and settings.llm_api_key:
        return OpenAICompatibleProvider(settings)
    return RuleBasedProvider()
