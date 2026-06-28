"""Connection — a link to an external data source (bank aggregator).

Manual/CSV usage doesn't require a Connection. This table exists so that when an
open-banking aggregator (e.g. Stitch) is added, OAuth tokens and sync state have
a home, and Accounts/Transactions can reference where they were pulled from.
"""
from sqlalchemy import JSON, DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from app.database import Base
from app.models.mixins import DataSource, Timestamped, UUIDPrimaryKey


class Connection(UUIDPrimaryKey, Timestamped, Base):
    __tablename__ = "connections"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    source: Mapped[DataSource] = mapped_column(Enum(DataSource), nullable=False)
    institution_name: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)

    # Encrypted credential/token blob — populated only for aggregator sources.
    # NOTE: encrypt at rest before storing real tokens (see services/crypto TODO).
    credentials: Mapped[dict | None] = mapped_column(JSON)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user = relationship("User", back_populates="connections")
    accounts = relationship("Account", back_populates="connection")
