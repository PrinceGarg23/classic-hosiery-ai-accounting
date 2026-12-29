"""Expense request/response schemas."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.core.constants import ExpenseCategory, PaymentMode
from app.schemas.common import ORMModel


class ExpenseCreate(BaseModel):
    """Payload for recording an operating expense."""

    category: ExpenseCategory
    expense_date: date
    amount: Decimal = Field(gt=0)
    payment_mode: PaymentMode = PaymentMode.CASH
    vendor_name: str | None = Field(default=None, max_length=200)
    notes: str | None = Field(default=None, max_length=500)


class ExpenseUpdate(BaseModel):
    """Partial expense edit; every field optional."""

    category: ExpenseCategory | None = None
    expense_date: date | None = None
    amount: Decimal | None = Field(default=None, gt=0)
    payment_mode: PaymentMode | None = None
    vendor_name: str | None = Field(default=None, max_length=200)
    notes: str | None = Field(default=None, max_length=500)


class ExpenseRead(ORMModel):
    """Expense as returned by the API."""

    id: int
    category: ExpenseCategory
    expense_date: date
    amount: Decimal
    payment_mode: PaymentMode
    vendor_name: str | None
    notes: str | None


class ExpenseCategoryTotal(BaseModel):
    """Total spent in one category for a period."""

    category: str
    amount: Decimal
    count: int


class ExpenseSummary(BaseModel):
    """Monthly expense total with category breakup."""

    year: int
    month: int
    total_amount: Decimal
    expense_count: int
    by_category: list[ExpenseCategoryTotal]
