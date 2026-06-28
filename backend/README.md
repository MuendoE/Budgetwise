# BudgetWise — Backend API

FastAPI + SQLAlchemy personal budgeting API. Manual entry and CSV import today;
the data model and import pipeline are built so a bank-feed aggregator (e.g.
Stitch open banking) plugs in later without a rewrite.

## Stack
- **FastAPI** (async web framework) + **Uvicorn**
- **SQLAlchemy 2.0** ORM — SQLite for dev, PostgreSQL (via `psycopg` v3) for prod
- **JWT** auth (bcrypt password hashing)
- **Pydantic v2** schemas

## Quick start
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # defaults work on SQLite out of the box
uvicorn app.main:app --reload   # http://localhost:8000
```
Interactive API docs: http://localhost:8000/docs

## Tests
```bash
pytest -q          # end-to-end smoke test of the full flow
```

## Architecture
```
app/
  config.py            Settings (env-driven; SQLite default, Postgres-ready)
  database.py          Engine + session + declarative Base
  core/security.py     Password hashing + JWT
  models/              ORM tables (User, Account, Category, Transaction,
                       Budget, Connection, CategorizationRule)
  schemas/             Pydantic request/response models
  services/
    categorization.py  Pluggable auto-categorisation engine (rules + keywords)
    importers/
      base.py          Shared persist pipeline: dedupe + categorise + balances
      csv_importer.py  Multi-bank CSV parser (FNB/Capitec/Std Bank/etc.)
    seeding.py         Default category seed for new users
  api/routes/          auth, accounts, categories, transactions, budgets,
                       imports, analytics
```

### Aggregator-readiness
Every `Account` and `Transaction` carries `source` (`manual`/`csv`/`stitch`),
an `external_id` (for dedupe), and a raw payload. A `Connection` table holds
future OAuth tokens + sync state. Adding live bank feeds = writing a new importer
that emits `ParsedTransaction`s into the existing `persist_transactions` pipeline.

## Production notes
- Set a strong `SECRET_KEY` and a Postgres `DATABASE_URL`.
- Replace the dev-time `create_all` with **Alembic** migrations.
- Encrypt `Connection.credentials` at rest before storing real bank tokens.
```
DATABASE_URL=postgresql+psycopg://user:pass@host:5432/budgetwise
```
