# BudgetWise

A robust personal budgeting app inspired by 22seven — built for South Africa
(ZAR, local merchant categorisation) but currency-agnostic.

- **Manual + CSV import today**, with the data model and import pipeline
  designed so a bank-feed aggregator (e.g. Stitch open banking) plugs in later
  without a rewrite.
- **Shared API → web + mobile.** The React web client and a future Expo mobile
  app both consume the same FastAPI backend.

## What works today
- Email/password auth (JWT)
- Accounts (cheque, savings, credit card, loan, investment, cash)
- Transactions: manual entry, filtering, search, recategorise, delete
- **CSV statement import** with multi-bank column detection + duplicate skipping
- **Auto-categorisation** engine (user rules + SA merchant keyword map)
- Budgets with live progress against actual spend
- Dashboard: net worth, monthly income/expense, spend-by-category

## Repository layout
```
budgetwise/
  backend/    FastAPI + SQLAlchemy API   (see backend/README.md)
  frontend/   React + Vite + TypeScript web client
```

## Run it locally

### 1. Backend (terminal 1)
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload          # http://localhost:8000  (docs at /docs)
```

### 2. Frontend (terminal 2)
```bash
cd frontend
npm install
npm run dev                            # http://localhost:5173
```
Open http://localhost:5173, register an account, add an account, then import a
CSV statement or add transactions manually.

## Tech stack
| Layer    | Choice |
|----------|--------|
| Backend  | FastAPI, SQLAlchemy 2.0, Pydantic v2, JWT (bcrypt) |
| Database | SQLite (dev) → PostgreSQL via `psycopg` v3 (prod) |
| Frontend | React 19, Vite, TypeScript, React Router |

## Roadmap (suggested next steps)
1. **Mobile app** — Expo/React Native sharing `frontend/src/api` + `types.ts`.
2. **Alembic migrations** — replace dev-time `create_all`.
3. **Bank aggregation** — implement a Stitch importer behind the existing
   `Connection` + `persist_transactions` pipeline; encrypt stored tokens.
4. **Recurring transactions, savings goals, net-worth-over-time charts.**
5. **Hardening** — rate limiting, refresh tokens, email verification, audit logs.

See `backend/README.md` for backend architecture and aggregator-readiness notes.
