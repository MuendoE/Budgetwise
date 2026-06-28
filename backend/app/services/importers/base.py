"""Importer contract shared by all transaction sources.

A source (CSV today, Stitch/open-banking tomorrow) produces a list of
`ParsedTransaction`s. `persist_transactions` then handles dedupe, auto-
categorisation, and balance updates uniformly — so every source benefits from
the same pipeline.
"""
from dataclasses import dataclass, field
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Account, Transaction
from app.models.mixins import DataSource, TransactionType
from app.services.categorization import categorize


@dataclass
class ParsedTransaction:
    date: date
    description: str
    amount: float  # always positive
    type: TransactionType
    merchant: str | None = None
    external_id: str | None = None
    raw: dict | None = field(default=None)


@dataclass
class ImportResult:
    imported: int = 0
    duplicates: int = 0
    auto_categorized: int = 0
    errors: list[str] = field(default_factory=list)


def persist_transactions(
    db: Session,
    user_id: str,
    account: Account,
    parsed: list[ParsedTransaction],
    source: DataSource,
) -> ImportResult:
    """Insert parsed transactions, skipping duplicates and auto-categorising."""
    result = ImportResult()
    # Track keys seen earlier in this same batch — autoflush is off, so freshly
    # added rows aren't yet visible to the dedupe queries below.
    seen_in_batch: set[tuple] = set()

    for p in parsed:
        key = (
            ("ext", p.external_id)
            if p.external_id
            else ("nat", p.date, p.amount, p.description)
        )
        if key in seen_in_batch:
            result.duplicates += 1
            continue

        # Dedupe against the DB: prefer external_id; else (date, amount, description).
        if p.external_id:
            exists = db.scalar(
                select(Transaction.id).where(
                    Transaction.account_id == account.id,
                    Transaction.external_id == p.external_id,
                )
            )
        else:
            exists = db.scalar(
                select(Transaction.id).where(
                    Transaction.account_id == account.id,
                    Transaction.date == p.date,
                    Transaction.amount == p.amount,
                    Transaction.description == p.description,
                )
            )
        if exists:
            result.duplicates += 1
            continue

        seen_in_batch.add(key)

        category_id = categorize(db, user_id, p.description, p.merchant)
        if category_id:
            result.auto_categorized += 1

        txn = Transaction(
            user_id=user_id,
            account_id=account.id,
            category_id=category_id,
            amount=p.amount,
            type=p.type,
            currency=account.currency,
            date=p.date,
            description=p.description,
            merchant=p.merchant,
            source=source,
            external_id=p.external_id,
            raw=p.raw,
        )
        db.add(txn)

        # Keep the account balance in sync.
        delta = p.amount if p.type == TransactionType.CREDIT else -p.amount
        account.balance = float(account.balance) + delta
        result.imported += 1

    db.commit()
    return result
