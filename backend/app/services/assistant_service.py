"""Natural-language assistant (Phase 2: LLM-ready provider abstraction).

Questions may be asked in English or Hinglish; responses are always
in professional English. A provider (rule-based by default, LLM when an API
key is configured — see ``llm_provider``) only classifies the intent;
every number in an answer comes from structured database queries, never
from the model.
"""

from datetime import date

from sqlalchemy.orm import Session

from app.core.constants import DEFAULT_LOW_STOCK_THRESHOLD, AssistantIntent
from app.repositories.entry_repository import EntryRepository
from app.repositories.item_repository import ItemRepository
from app.repositories.party_repository import PartyRepository
from app.schemas.assistant import AssistantAnswer
from app.services.dashboard_service import DashboardService
from app.services.expense_service import ExpenseService
from app.services.llm_provider import LLMProvider, RuleBasedProvider, get_llm_provider
from app.services.report_service import ReportService
from app.utils.dates import month_start
from app.utils.money import format_inr, to_money


class AssistantService:
    """Answers business questions from structured data."""

    def __init__(self, db: Session, provider: LLMProvider | None = None) -> None:
        self.db = db
        self.provider = provider or get_llm_provider()
        self.entries = EntryRepository(db)
        self.items = ItemRepository(db)
        self.parties = PartyRepository(db)
        self.dashboard = DashboardService(db)
        self.expenses = ExpenseService(db)
        self.reports = ReportService(db)

    def answer(self, question: str, today: date | None = None) -> AssistantAnswer:
        """Answer one question; unknown questions return a help message."""
        intent = self.provider.classify_intent(question)
        handler = {
            AssistantIntent.TOP_SELLING_ITEM: self._top_selling,
            AssistantIntent.OUTSTANDING_DUES: self._outstanding_dues,
            AssistantIntent.LOW_STOCK: self._low_stock,
            AssistantIntent.SALES_SUMMARY: self._sales_summary,
            AssistantIntent.EXPENSES_SUMMARY: self._expenses_summary,
            AssistantIntent.PROFIT_SUMMARY: self._profit_summary,
            AssistantIntent.GST_PAYABLE: self._gst_payable,
        }.get(intent)
        if handler is None:
            return AssistantAnswer(
                intent=AssistantIntent.HELP,
                answer=(
                    "I can answer questions about your best-selling item, outstanding receivables, "
                    "low-stock items, sales, expenses, profit, and GST payable for this month."
                ),
                data={"supported_intents": [i.value for i in AssistantIntent]},
                provider=self.provider.name,
            )
        answer = handler(today or date.today())
        answer.provider = self.provider.name
        return answer

    def _top_selling(self, today: date) -> AssistantAnswer:
        result = self.entries.top_selling_item(month_start(today))
        if result is None:
            return AssistantAnswer(
                intent=AssistantIntent.TOP_SELLING_ITEM,
                answer="No sales have been recorded this month yet.",
                data={},
            )
        item, quantity, revenue = result
        return AssistantAnswer(
            intent=AssistantIntent.TOP_SELLING_ITEM,
            answer=(
                f"Best-selling item this month: {item.name} — {quantity} {item.unit}, "
                f"{format_inr(revenue)} in sales."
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
            answer=f"Total outstanding receivables are {format_inr(summary.receivables)}.",
            data={"receivables": str(summary.receivables), "top_dues": top},
        )

    def _low_stock(self, today: date) -> AssistantAnswer:
        items = self.items.low_stock(DEFAULT_LOW_STOCK_THRESHOLD)
        names = ", ".join(f"{i.name} ({i.stock_quantity} {i.unit})" for i in items[:5])
        answer = (
            f"{len(items)} item(s) are low on stock: {names}."
            if items
            else "No items are low on stock. Inventory levels look healthy."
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
                f"Sales today total {format_inr(summary.sales_today)}; "
                f"sales this month total {format_inr(summary.sales_this_month)}."
            ),
            data={
                "sales_today": str(summary.sales_today),
                "sales_this_month": str(summary.sales_this_month),
            },
        )

    def _expenses_summary(self, today: date) -> AssistantAnswer:
        summary = self.expenses.monthly_summary(today.year, today.month)
        top = summary.by_category[0] if summary.by_category else None
        detail = (
            f" The largest category is {top.category} at {format_inr(top.amount)}." if top else ""
        )
        return AssistantAnswer(
            intent=AssistantIntent.EXPENSES_SUMMARY,
            answer=(
                f"Expenses this month total {format_inr(summary.total_amount)} "
                f"across {summary.expense_count} entries.{detail}"
            ),
            data={
                "total_amount": str(summary.total_amount),
                "expense_count": summary.expense_count,
                "by_category": [row.model_dump(mode="json") for row in summary.by_category],
            },
        )

    def _profit_summary(self, today: date) -> AssistantAnswer:
        report = self.reports.profit(today.year, today.month)
        return AssistantAnswer(
            intent=AssistantIntent.PROFIT_SUMMARY,
            answer=(
                f"Estimated net profit this month is "
                f"{format_inr(report.net_profit_estimate)} "
                f"({report.net_margin_percent}% margin) on sales of "
                f"{format_inr(report.sales_taxable_value)}. "
                "This is an estimate based on purchase prices."
            ),
            data={
                "sales_taxable_value": str(report.sales_taxable_value),
                "gross_profit": str(report.gross_profit),
                "total_expenses": str(report.total_expenses),
                "net_profit_estimate": str(report.net_profit_estimate),
                "net_margin_percent": str(report.net_margin_percent),
            },
        )

    def _gst_payable(self, today: date) -> AssistantAnswer:
        summary = self.reports.gst_summary(today.year, today.month)
        if summary.net_tax_payable >= 0:
            answer = (
                f"Net GST payable this month is {format_inr(summary.net_tax_payable)} "
                f"(output tax {format_inr(summary.sales.total_tax)} minus input credit "
                f"{format_inr(summary.purchases.total_tax)}). "
                "Please reconcile with your accountant before filing."
            )
        else:
            answer = (
                f"No GST is payable this month; excess input credit of "
                f"{format_inr(-summary.net_tax_payable)} carries forward. "
                "Please reconcile with your accountant before filing."
            )
        return AssistantAnswer(
            intent=AssistantIntent.GST_PAYABLE,
            answer=answer,
            data={
                "output_tax": str(summary.sales.total_tax),
                "input_credit": str(summary.purchases.total_tax),
                "net_tax_payable": str(summary.net_tax_payable),
            },
        )


def detect_intent(question: str) -> AssistantIntent:
    """Rule-based intent detection (kept for tests and offline use)."""
    return RuleBasedProvider().classify_intent(question)
