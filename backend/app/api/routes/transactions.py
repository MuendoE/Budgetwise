"""CRUD + filtering for transactions. Manual creates/edits keep account balances
in sync and run auto-categorisation when no category is supplied."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Account, Transaction, User
from app.models.mixins import TransactionType
from app.schemas.transaction import (
    TransactionCreate,
    TransactionList,
    TransactionOut,
    TransactionUpdate,
)
from app.services.categorization import categorize

router = APIRouter(prefix="/transactions", tags=["transactions"])


def _signed(amount: float, type_: TransactionType) -> float:
    return float(amount) if type_ == TransactionType.CREDIT else -float(amount)


def _get_owned(db: Session, user: User, txn_id: str) -> Transaction:
    txn = db.get(Transaction, txn_id)
    if not txn or txn.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Transaction not found")
    return txn


@router.get("", response_model=TransactionList)
def list_transactions(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    account_id: str | None = None,
    category_id: str | None = None,
    type: TransactionType | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    search: str | None = None,
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
):
    conditions = [Transaction.user_id == user.id]
    if account_id:
        conditions.append(Transaction.account_id == account_id)
    if category_id:
        conditions.append(Transaction.category_id == category_id)
    if type:
        conditions.append(Transaction.type == type)
    if date_from:
        conditions.append(Transaction.date >= date_from)
    if date_to:
        conditions.append(Transaction.date <= date_to)
    if search:
        like = f"%{search.lower()}%"
        conditions.append(func.lower(Transaction.description).like(like))

    total = db.scalar(select(func.count()).select_from(Transaction).where(*conditions))
    items = db.scalars(
        select(Transaction)
        .where(*conditions)
        .order_by(Transaction.date.desc(), Transaction.created_at.desc())
        .limit(limit)
        .offset(offset)
    ).all()
    return TransactionList(items=items, total=total or 0, limit=limit, offset=offset)


@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    account = db.get(Account, payload.account_id)
    if not account or account.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Account not found")

    category_id = payload.category_id
    if not category_id:
        category_id = categorize(db, user.id, payload.description, payload.merchant)

    txn = Transaction(
        user_id=user.id,
        account_id=account.id,
        category_id=category_id,
        amount=payload.amount,
        type=payload.type,
        currency=account.currency,
        date=payload.date,
        description=payload.description,
        merchant=payload.merchant,
        notes=payload.notes,
        is_transfer=payload.is_transfer,
        is_categorized_by_user=bool(payload.category_id),
    )
    db.add(txn)
    account.balance = float(account.balance) + _signed(payload.amount, payload.type)
    db.commit()
    db.refresh(txn)
    return txn


@router.patch("/{txn_id}", response_model=TransactionOut)
def update_transaction(
    txn_id: str,
    payload: TransactionUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    txn = _get_owned(db, user, txn_id)
    account = db.get(Account, txn.account_id)

    # Reverse the old balance effect before applying changes.
    old_effect = _signed(txn.amount, txn.type)

    data = payload.model_dump(exclude_unset=True)
    if "category_id" in data:
        txn.is_categorized_by_user = True
    for field, value in data.items():
        setattr(txn, field, value)

    new_effect = _signed(txn.amount, txn.type)
    if account:
        account.balance = float(account.balance) - old_effect + new_effect

    db.commit()
    db.refresh(txn)
    return txn


@router.delete("/{txn_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    txn_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    txn = _get_owned(db, user, txn_id)
    account = db.get(Account, txn.account_id)
    if account:
        account.balance = float(account.balance) - _signed(txn.amount, txn.type)
    db.delete(txn)
    db.commit()
