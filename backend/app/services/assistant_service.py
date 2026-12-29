"""Natural-language assistant (Phase 1: deterministic intent parser).

Questions arrive in English or Hinglish ("is mahine sabse zyada kya bika?",
"udhaar kitna hai?", "stock kam kiska hai?"). The parser maps them to the
same structured service/repository queries the REST API uses, so every
number in an answer comes from the database — never invented.

Phase 2 replaces ``detect_intent`` with LLM tool-calling over these same
query methods; the answer contract stays identical.
"""

from datetime import date

from sqlalchemy.orm import Session

from app.core.constants import DEFAULT_LOW_STOCK_THRESHOLD, AssistantIntent
from app.repositories.entry_repository import EntryRepository
from app.repositories.item_repository import ItemRepository
from app.repositories.party_repository import PartyRepository
from app.schemas.assistant import AssistantAnswer
from app.services.dashboard_service import DashboardService
from app.utils.dates import month_start
from app.utils.money import format_inr, to_money

# Keyword sets per intent (English + Hinglish). Order matters: first match wins.
_INTENT_KEYWORDS: list[tuple[AssistantIntent, tuple[str, ...]]] = [
    (AssistantIntent.TOP_SELLING_ITEM, ("sabse zyada", "top selling", "best selling", "bika")),
    (AssistantIntent.OUTSTANDING_DUES, ("udhaar", "udhar", "dues", "baaki", "baki", "receivable")),
    (AssistantIntent.LOW_STOCK, ("low stock", "stock kam", "khatam", "reorder")),
    (AssistantIntent.SALES_SUMMARY, ("sale", "sales", "bikri", "aaj kitna", "summary")),
]


def detect_intent(question: str) -> AssistantIntent:
    """Map a plain-language question to an intent (keyword based, Phase 1)."""
    text = question.strip().lower()
    for intent, keywords in _INTENT_KEYWORDS:
        if any(keyword in text for keyword in keywords):
            return intent
    return AssistantIntent.HELP


class AssistantService:
    """Answers shop questions from structured data."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.entries = EntryRepository(db)
        self.items = ItemRepository(db)
        self.parties = PartyRepository(db)
        self.dashboard = DashboardService(db)

    def answer(self, question: str, today: date | None = None) -> AssistantAnswer:
        """Answer one question; unknown questions return a help message."""
        intent = detect_intent(question)
        handler = {
            AssistantIntent.TOP_SELLING_ITEM: self._top_selling,
            AssistantIntent.OUTSTANDING_DUES: self._outstanding_dues,
            AssistantIntent.LOW_STOCK: self._low_stock,
            AssistantIntent.SALES_SUMMARY: self._sales_summary,
        }.get(intent)
        if handler is None:
            return AssistantAnswer(
                intent=AssistantIntent.HELP,
                answer=(
                    "Main in sawalon ke jawab de sakta hoon: sabse zyada kya bika, "
                    "udhaar kitna hai, low stock kiska hai, aaj/is mahine ki sale kitni hai."
                ),
                data={"supported_intents": [i.value for i in AssistantIntent]},
            )
        return handler(today or date.today())

    def _top_selling(self, today: date) -> AssistantAnswer:
        result = self.entries.top_selling_item(month_start(today))
        if result is None:
            return AssistantAnswer(
                intent=AssistantIntent.TOP_SELLING_ITEM,
                answer="Is mahine abhi tak koi sale entry nahi hai.",
                data={},
            )
        item, quantity, revenue = result
        return AssistantAnswer(
            intent=AssistantIntent.TOP_SELLING_ITEM,
            answer=(
                f"Sabse zyada bika: {item.name} — {quantity} {item.unit}, "
                f"{format_inr(revenue)} ki sale (is mahine)."
            ),
            data={
                "item_id": item.id,
                "item_name": item.name,
                "quantity_sold": quantity,
                "unit": item.unit,
                "revenue": str(to_money(revenue)),
            },
        )

    def _outstanding_dues(self, today: date) -> AssistantAnswer:
        summary = self.dashboard.summary(today)
        top = []
        for party_id, due in self.entries.parties_with_dues():
            party = self.parties.get_by_id(party_id)
            top.append(
                {
                    "party_id": party_id,
                    "party_name": party.name if party else None,
                    "amount_due": str(to_money(due)),
                }
            )
        return AssistantAnswer(
            intent=AssistantIntent.OUTSTANDING_DUES,
            answer=f"Customers se kul udhaar {format_inr(summary.receivables)} baaki hai.",
            data={"receivables": str(summary.receivables), "top_dues": top},
        )

    def _low_stock(self, today: date) -> AssistantAnswer:
        items = self.items.low_stock(DEFAULT_LOW_STOCK_THRESHOLD)
        names = ", ".join(f"{i.name} ({i.stock_quantity} {i.unit})" for i in items[:5])
        answer = (
            f"{len(items)} items ka stock kam hai: {names}."
            if items
            else "Kisi item ka stock kam nahi hai. Sab theek hai."
        )
        return AssistantAnswer(
            intent=AssistantIntent.LOW_STOCK,
            answer=answer,
            data={
                "threshold": DEFAULT_LOW_STOCK_THRESHOLD,
                "items": [
                    {"item_id": i.id, "name": i.name, "stock_quantity": i.stock_quantity}
                    for i in items
                ],
            },
        )

    def _sales_summary(self, today: date) -> AssistantAnswer:
        summary = self.dashboard.summary(today)
        return AssistantAnswer(
            intent=AssistantIntent.SALES_SUMMARY,
            answer=(
                f"Aaj ki sale {format_inr(summary.sales_today)}, "
                f"is mahine ki kul sale {format_inr(summary.sales_this_month)}."
            ),
            data={
                "sales_today": str(summary.sales_today),
                "sales_this_month": str(summary.sales_this_month),
            },
        )
