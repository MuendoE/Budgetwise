"""Budgets with live progress against actual spend in the current period."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Budget, Category, Transaction, User
from app.models.budget import BudgetPeriod
from app.models.mixins import TransactionType
from app.schemas.budget import BudgetCreate, BudgetOut, BudgetProgress, BudgetUpdate

router = APIRouter(prefix="/budgets", tags=["budgets"])


def _period_start(period: BudgetPeriod, today: date) -> date:
    if period == BudgetPeriod.WEEKLY:
        return today.fromordinal(today.toordinal() - today.weekday())
    if period == BudgetPeriod.YEARLY:
        return today.replace(month=1, day=1)
    return today.replace(day=1)  # monthly


def _get_owned(db: Session, user: User, budget_id: str) -> Budget:
    budget = db.get(Budget, budget_id)
    if not budget or budget.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Budget not found")
    return budget


def _progress(db: Session, budget: Budget) -> BudgetProgress:
    start = _period_start(budget.period, date.today())
    spent = db.scalar(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == budget.user_id,
            Transaction.category_id == budget.category_id,
            Transaction.type == TransactionType.DEBIT,
            Transaction.date >= start,
        )
    ) or 0
    spent = float(spent)
    amount = float(budget.amount)
    category = db.get(Category, budget.category_id)
    return BudgetProgress(
        id=budget.id,
        category_id=budget.category_id,
        name=budget.name,
        amount=amount,
        period=budget.period,
        currency=budget.currency,
        spent=spent,
        remaining=amount - spent,
        percent=round(spent / amount * 100, 1) if amount else 0.0,
        category_name=category.name if category else "Unknown",
    )


@router.get("", response_model=list[BudgetProgress])
def list_budgets(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    budgets = db.scalars(select(Budget).where(Budget.user_id == user.id)).all()
    return [_progress(db, b) for b in budgets]


@router.post("", response_model=BudgetOut, status_code=status.HTTP_201_CREATED)
def create_budget(
    payload: BudgetCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    category = db.get(Category, payload.category_id)
    if not category or category.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Category not found")
    budget = Budget(
        user_id=user.id,
        category_id=payload.category_id,
        name=payload.name,
        amount=payload.amount,
        period=payload.period,
        currency=payload.currency,
    )
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return budget


@router.patch("/{budget_id}", response_model=BudgetOut)
def update_budget(
    budget_id: str,
    payload: BudgetUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    budget = _get_owned(db, user, budget_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(budget, field, value)
    db.commit()
    db.refresh(budget)
    return budget


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(
    budget_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    budget = _get_owned(db, user, budget_id)
    db.delete(budget)
    db.commit()
