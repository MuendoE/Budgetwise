"""Application configuration loaded from environment variables.

Uses SQLite by default for instant local development. Set DATABASE_URL to a
PostgreSQL DSN in production (e.g. postgresql+psycopg2://user:pass@host/db).
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Core
    app_name: str = "BudgetWise"
    environment: str = "development"
    debug: bool = True

    # Database — SQLite for dev, swap DATABASE_URL for Postgres in prod
    database_url: str = "sqlite:///./budgetwise.db"

    # Auth
    secret_key: str = "change-me-in-production-use-a-long-random-string"
    access_token_expire_minutes: int = 60 * 24 * 7  # 7 days
    algorithm: str = "HS256"

    # CORS — comma-separated list of allowed origins for the web/mobile clients
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # Localisation defaults (South Africa)
    default_currency: str = "ZAR"
    default_locale: str = "en-ZA"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def sqlalchemy_database_url(self) -> str:
        """Normalise the DSN for SQLAlchemy + psycopg v3.

        Managed Postgres providers (Render, Heroku, Railway) hand out URLs like
        `postgres://...` or `postgresql://...`, but the psycopg v3 driver needs
        the `postgresql+psycopg://` prefix.
        """
        url = self.database_url
        if url.startswith("postgres://"):
            url = "postgresql+psycopg://" + url[len("postgres://"):]
        elif url.startswith("postgresql://"):
            url = "postgresql+psycopg://" + url[len("postgresql://"):]
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
