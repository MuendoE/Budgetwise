"""Financial account (bank account, credit card, cash wallet, investment...)."""
from sqlalchemy import Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import AccountType, DataSource, Timestamped, UUIDPrimaryKey


class Account(UUIDPrimaryKey, Timestamped, Base):
    __tablename__ = "accounts"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    connection_id: Mapped[str | None] = mapped_column(
        ForeignKey("connections.id", ondelete="SET NULL"), index=True
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    institution: Mapped[str | None] = mapped_column(String(255))
    type: Mapped[AccountType] = mapped_column(Enum(AccountType), default=AccountType.CHEQUE)
    currency: Mapped[str] = mapped_column(String(3), default="ZAR", nullable=False)

    # Running balance, kept in sync as transactions are added.
    balance: Mapped[float] = mapped_column(Numeric(18, 2), default=0)

    # Aggregator-readiness: where this account came from and its external id.
    source: Mapped[DataSource] = mapped_column(Enum(DataSource), default=DataSource.MANUAL)
    external_id: Mapped[str | None] = mapped_column(String(255), index=True)

    user = relationship("User", back_populates="accounts")
    connection = relationship("Connection", back_populates="accounts")
    transactions = relationship(
        "Transaction", back_populates="account", cascade="all, delete-orphan"
    )
