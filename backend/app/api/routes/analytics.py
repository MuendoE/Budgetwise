"""Dashboard analytics: net worth, income/expense totals, and spend-by-category."""
from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Account, Category, Transaction, User
from app.models.mixins import TransactionType

router = APIRouter(prefix="/analytics", tags=["analytics"])


class CategorySpend(BaseModel):
    category_id: str | None
    category_name: str
    total: float


class DashboardSummary(BaseModel):
    net_worth: float
    total_balance: float
    income_this_month: float
    expenses_this_month: float
    net_this_month: float
    spend_by_category: list[CategorySpend]
    currency: str


@router.get("/summary", response_model=DashboardSummary)
def summary(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    month_start = date.today().replace(day=1)

    total_balance = float(
        db.scalar(
            select(func.coalesce(func.sum(Account.balance), 0)).where(
                Account.user_id == user.id
            )
        )
        or 0
    )

    def _sum(type_: TransactionType) -> float:
        return float(
            db.scalar(
                select(func.coalesce(func.sum(Transaction.amount), 0)).where(
                    Transaction.user_id == user.id,
                    Transaction.type == type_,
                    Transaction.date >= month_start,
                    Transaction.is_transfer.is_(False),
                )
            )
            or 0
        )

    income = _sum(TransactionType.CREDIT)
    expenses = _sum(TransactionType.DEBIT)

    rows = db.execute(
        select(
            Transaction.category_id,
            func.coalesce(Category.name, "Uncategorized"),
            func.sum(Transaction.amount),
        )
        .join(Category, Category.id == Transaction.category_id, isouter=True)
        .where(
            Transaction.user_id == user.id,
            Transaction.type == TransactionType.DEBIT,
            Transaction.date >= month_start,
            Transaction.is_transfer.is_(False),
        )
        .group_by(Transaction.category_id, Category.name)
        .order_by(func.sum(Transaction.amount).desc())
    ).all()

    spend_by_category = [
        CategorySpend(category_id=cid, category_name=name, total=float(total))
        for cid, name, total in rows
    ]

    return DashboardSummary(
        net_worth=total_balance,
        total_balance=total_balance,
        income_this_month=income,
        expenses_this_month=expenses,
        net_this_month=income - expenses,
        spend_by_category=spend_by_category,
        currency=user.currency,
    )
