"""Expense queries."""

from datetime import date

from sqlalchemy import select

from app.core.constants import ExpenseCategory
from app.models.expense import Expense
from app.repositories.base import BaseRepository


class ExpenseRepository(BaseRepository[Expense]):
    """Expense persistence and filtered listing."""

    model = Expense

    def list_expenses(
        self,
        skip: int,
        limit: int,
        category: ExpenseCategory | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        search: str | None = None,
    ) -> list[Expense]:
        """Expenses newest first, with optional filters."""
        stmt = select(Expense)
        if category is not None:
            stmt = stmt.where(Expense.category == category)
        if date_from is not None:
            stmt = stmt.where(Expense.expense_date >= date_from)
        if date_to is not None:
            stmt = stmt.where(Expense.expense_date <= date_to)
        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(Expense.vendor_name.ilike(pattern) | Expense.notes.ilike(pattern))
        stmt = (
            stmt.order_by(Expense.expense_date.desc(), Expense.id.desc()).offset(skip).limit(limit)
        )
        return list(self.db.scalars(stmt))
