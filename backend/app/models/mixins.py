"""Shared column mixins and enums used across models."""
import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column


def _uuid() -> str:
    return str(uuid.uuid4())


class UUIDPrimaryKey:
    """String UUID primary key — portable across SQLite and Postgres."""

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)


class Timestamped:
    """created_at / updated_at audit columns."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class DataSource(str, enum.Enum):
    """Where a record originated. Adding an aggregator = adding a value here."""

    MANUAL = "manual"
    CSV = "csv"
    STITCH = "stitch"  # reserved for future open-banking integration


class AccountType(str, enum.Enum):
    CHEQUE = "cheque"
    SAVINGS = "savings"
    CREDIT_CARD = "credit_card"
    LOAN = "loan"
    INVESTMENT = "investment"
    CASH = "cash"
    OTHER = "other"


class TransactionType(str, enum.Enum):
    DEBIT = "debit"   # money out
    CREDIT = "credit"  # money in
