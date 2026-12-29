"""Expense endpoints: CRUD plus monthly summary."""

from datetime import date

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.deps import get_current_user, get_expense_service
from app.core.constants import ExpenseCategory
from app.models.user import User
from app.schemas.common import Pagination
from app.schemas.expense import ExpenseCreate, ExpenseRead, ExpenseSummary, ExpenseUpdate
from app.services.expense_service import ExpenseService

router = APIRouter()


@router.post("", response_model=ExpenseRead, status_code=status.HTTP_201_CREATED)
def create_expense(
    payload: ExpenseCreate,
    user: User = Depends(get_current_user),
    service: ExpenseService = Depends(get_expense_service),
) -> ExpenseRead:
    """Record an operating expense."""
    return service.create_expense(payload, actor=user)  # type: ignore[return-value]


@router.get("", response_model=list[ExpenseRead])
def list_expenses(
    category: ExpenseCategory | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    search: str | None = Query(default=None, max_length=100),
    pagination: Pagination = Depends(),
    service: ExpenseService = Depends(get_expense_service),
) -> list[ExpenseRead]:
    """List expenses, newest first, with filters."""
    return service.list_expenses(  # type: ignore[return-value]
        pagination.skip,
        pagination.limit,
        category=category,
        date_from=date_from,
        date_to=date_to,
        search=search,
    )


@router.get("/summary", response_model=ExpenseSummary)
def expense_summary(
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    service: ExpenseService = Depends(get_expense_service),
) -> ExpenseSummary:
    """Monthly expense total and category breakup."""
    today = date.today()
    return service.monthly_summary(year or today.year, month or today.month)


@router.patch("/{expense_id}", response_model=ExpenseRead)
def update_expense(
    expense_id: int,
    payload: ExpenseUpdate,
    user: User = Depends(get_current_user),
    service: ExpenseService = Depends(get_expense_service),
) -> ExpenseRead:
    """Edit an expense."""
    return service.update_expense(expense_id, payload, actor=user)  # type: ignore[return-value]


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    user: User = Depends(get_current_user),
    service: ExpenseService = Depends(get_expense_service),
) -> Response:
    """Delete an expense."""
    service.delete_expense(expense_id, actor=user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
