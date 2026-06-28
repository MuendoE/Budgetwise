"""BudgetWise API entrypoint."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    accounts,
    analytics,
    auth,
    budgets,
    categories,
    imports,
    transactions,
)
from app.config import settings
from app.database import Base, engine
from app import models  # noqa: F401 — ensures all models register on Base.metadata


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Dev convenience: create tables on startup. In production use Alembic migrations.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=f"{settings.app_name} API",
    version="0.1.0",
    description="Personal budgeting API — manual + CSV today, bank aggregation ready.",
    lifespan=lifespan,
)

# Auth is Bearer-token based (no cookies), so a wildcard origin is acceptable for
# a test/preview environment. With "*" we must disable credentials per the CORS spec.
_origins = settings.cors_origin_list
_allow_all = "*" in _origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if _allow_all else _origins,
    allow_credentials=not _allow_all,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api"
for router in (
    auth.router,
    accounts.router,
    categories.router,
    transactions.router,
    budgets.router,
    imports.router,
    analytics.router,
):
    app.include_router(router, prefix=API_PREFIX)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok", "app": settings.app_name, "environment": settings.environment}
