"""Pluggable auto-categorisation engine.

Resolution order for a transaction:
  1. User-defined CategorizationRules (highest priority first).
  2. Built-in keyword map derived from the default categories.

The single public entry point is `categorize()`. To swap in an ML classifier
later, implement the same signature and call it from here — the import pipeline
and API need no changes.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category, CategorizationRule
from app.services.defaults import DEFAULT_CATEGORIES

# Build {keyword: category_name} once at import time.
_KEYWORD_TO_CATEGORY: dict[str, str] = {}
for _name, _is_income, _icon, _keywords in DEFAULT_CATEGORIES:
    for _kw in _keywords:
        _KEYWORD_TO_CATEGORY[_kw.lower()] = _name


def categorize(db: Session, user_id: str, description: str, merchant: str | None) -> str | None:
    """Return a category id for the transaction, or None if nothing matches."""
    haystack = f"{merchant or ''} {description or ''}".lower()

    # 1) User rules, highest priority first.
    rules = db.scalars(
        select(CategorizationRule)
        .where(CategorizationRule.user_id == user_id)
        .order_by(CategorizationRule.priority.desc())
    ).all()
    for rule in rules:
        if rule.match_text.lower() in haystack:
            return rule.category_id

    # 2) Built-in keyword map -> resolve to this user's category by name.
    for keyword, category_name in _KEYWORD_TO_CATEGORY.items():
        if keyword in haystack:
            cat = db.scalar(
                select(Category).where(
                    Category.user_id == user_id, Category.name == category_name
                )
            )
            if cat:
                return cat.id

    return None
