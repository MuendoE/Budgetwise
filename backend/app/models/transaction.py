"""A single money movement on an account."""
from datetime import date as date_cls

from sqlalchemy import JSON, Boolean, Date, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import DataSource, Timestamped, TransactionType, UUIDPrimaryKey


class Transaction(UUIDPrimaryKey, Timestamped, Base):
    __tablename__ = "transactions"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    account_id: Mapped[str] = mapped_column(
        ForeignKey("accounts.id", ondelete="CASCADE"), index=True
    )
    category_id: Mapped[str | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"), index=True
    )

    # Always stored positive; direction is captured by `type`.
    amount: Mapped[float] = mapped_column(Numeric(18, 2), nullable=False)
    type: Mapped[TransactionType] = mapped_column(Enum(TransactionType), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="ZAR", nullable=False)

    date: Mapped[date_cls] = mapped_column(Date, index=True, nullable=False)
    description: Mapped[str] = mapped_column(String(512), nullable=False)
    merchant: Mapped[str | None] = mapped_column(String(255), index=True)
    notes: Mapped[str | None] = mapped_column(Text)

    is_transfer: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # True once a user manually sets the category, so auto-categorisation won't override.
    is_categorized_by_user: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    pending: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Aggregator-readiness: origin, external id for dedupe, and raw payload.
    source: Mapped[DataSource] = mapped_column(Enum(DataSource), default=DataSource.MANUAL)
    external_id: Mapped[str | None] = mapped_column(String(255), index=True)
    raw: Mapped[dict | None] = mapped_column(JSON)

    user = relationship("User", back_populates="transactions")
    account = relationship("Account", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")
