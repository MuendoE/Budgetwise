"""Seed a newly-registered user with the default category set."""
from sqlalchemy.orm import Session

from app.models import Category
from app.services.defaults import DEFAULT_CATEGORIES


def seed_default_categories(db: Session, user_id: str) -> None:
    for name, is_income, icon, _keywords in DEFAULT_CATEGORIES:
        db.add(
            Category(
                user_id=user_id,
                name=name,
                is_income=is_income,
                icon=icon,
                is_system=True,
            )
        )
    db.commit()
