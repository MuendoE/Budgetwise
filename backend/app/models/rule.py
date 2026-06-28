"""User-defined auto-categorisation rules.

The categorisation engine matches a transaction's merchant/description against
these rules (and a built-in keyword map) to assign a category automatically.
This rule-based approach is intentionally pluggable so an ML classifier can be
swapped in later without changing the import pipeline.
"""
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import Timestamped, UUIDPrimaryKey


class CategorizationRule(UUIDPrimaryKey, Timestamped, Base):
    __tablename__ = "categorization_rules"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    category_id: Mapped[str] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"), index=True
    )

    # Substring matched case-insensitively against merchant + description.
    match_text: Mapped[str] = mapped_column(String(255), nullable=False)
    # Higher priority wins when multiple rules match.
    priority: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    category = relationship("Category")
    user = relationship("User", back_populates="rules")
