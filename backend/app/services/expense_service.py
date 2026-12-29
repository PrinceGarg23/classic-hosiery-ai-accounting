"""Expense business logic: CRUD plus monthly category summary."""

import calendar
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.constants import ZERO_MONEY, AuditAction, AuditEntity, ExpenseCategory
from app.core.exceptions import NotFoundError, ValidationError
from app.models.expense import Expense
from app.models.user import User
from app.repositories.expense_repository import ExpenseRepository
from app.schemas.expense import (
    ExpenseCategoryTotal,
    ExpenseCreate,
    ExpenseSummary,
    ExpenseUpdate,
)
from app.services.audit_service import record_audit
from app.utils.money import to_money


class ExpenseService:
    """Record and summarise operating expenses."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.expenses = ExpenseRepository(db)

    def create_expense(self, payload: ExpenseCreate, actor: User | None = None) -> Expense:
        """Create an expense and audit it."""
        expense = Expense(
            category=payload.category,
            expense_date=payload.expense_date,
            amount=to_money(payload.amount),
            payment_mode=payload.payment_mode,
            vendor_name=payload.vendor_name,
            notes=payload.notes,
            created_by_user_id=actor.id if actor else None,
        )
        self.expenses.add(expense)
        record_audit(
            self.db,
            actor,
            AuditAction.CREATED,
            AuditEntity.EXPENSE,
            expense.id,
            f"Expense recorded: {expense.category.value} {expense.amount}",
        )
        self.db.commit()
        return self.get_expense(expense.id)

    def get_expense(self, expense_id: int) -> Expense:
        """Fetch one expense or raise ``NotFoundError``."""
        expense = self.expenses.get_by_id(expense_id)
        if expense is None:
            raise NotFoundError(f"Expense {expense_id} not found")
        return expense

    def list_expenses(self, skip: int, limit: int, **filters) -> list[Expense]:  # noqa: ANN003
        """List expenses with optional category/date/search filters."""
        if (
            filters.get("date_from")
            and filters.get("date_to")
            and filters["date_to"] < filters["date_from"]
        ):
            raise ValidationError("date_to must be on or after date_from")
        return self.expenses.list_expenses(skip, limit, **filters)

    def update_expense(
        self, expense_id: int, payload: ExpenseUpdate, actor: User | None = None
    ) -> Expense:
        """Partially update an expense."""
        expense = self.get_expense(expense_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(expense, field, to_money(value) if field == "amount" and value else value)
        record_audit(
            self.db,
            actor,
            AuditAction.UPDATED,
            AuditEntity.EXPENSE,
            expense.id,
            f"Expense updated: {expense.category.value} {expense.amount}",
        )
        self.db.commit()
        return self.get_expense(expense_id)

    def delete_expense(self, expense_id: int, actor: User | None = None) -> None:
        """Delete an expense."""
        expense = self.get_expense(expense_id)
        record_audit(
            self.db,
            actor,
            AuditAction.DELETED,
            AuditEntity.EXPENSE,
            expense.id,
            f"Expense deleted: {expense.category.value} {expense.amount}",
        )
        self.db.delete(expense)
        self.db.commit()

    def monthly_summary(self, year: int, month: int) -> ExpenseSummary:
        """Total and category breakup for one calendar month."""
        if not 1 <= month <= 12:
            raise ValidationError("month must be between 1 and 12")
        start = date(year, month, 1)
        end = date(year, month, calendar.monthrange(year, month)[1])
        rows = self.db.execute(
            select(Expense.category, func.count(Expense.id), func.sum(Expense.amount))
            .where(Expense.expense_date >= start, Expense.expense_date <= end)
            .group_by(Expense.category)
            .order_by(func.sum(Expense.amount).desc())
        ).all()
        by_category = [
            ExpenseCategoryTotal(
                category=category.value if isinstance(category, ExpenseCategory) else str(category),
                amount=to_money(Decimal(amount or 0)),
                count=int(count or 0),
            )
            for category, count, amount in rows
        ]
        return ExpenseSummary(
            year=year,
            month=month,
            total_amount=to_money(sum((r.amount for r in by_category), ZERO_MONEY)),
            expense_count=sum(r.count for r in by_category),
            by_category=by_category,
        )

    def total_between(self, start: date, end: date) -> Decimal:
        """Total expenses in a date range (dashboard/profit use)."""
        value = self.db.scalar(
            select(func.coalesce(func.sum(Expense.amount), 0)).where(
                Expense.expense_date >= start, Expense.expense_date <= end
            )
        )
        return to_money(Decimal(value or 0))
