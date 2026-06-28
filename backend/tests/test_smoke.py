"""End-to-end smoke test covering register -> account -> CSV import ->
auto-categorisation -> budget progress -> dashboard. Runs against a temp SQLite db.
"""
import io
import os
import tempfile

import pytest


@pytest.fixture()
def client():
    # Point the app at a throwaway SQLite file before importing anything.
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as c:
        yield c

    os.remove(db_path)


def _auth_headers(client) -> dict:
    r = client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "supersecret1", "full_name": "Test"},
    )
    assert r.status_code == 201, r.text
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_full_flow(client):
    headers = _auth_headers(client)

    # Default categories were seeded.
    cats = client.get("/api/categories", headers=headers).json()
    names = {c["name"] for c in cats}
    assert "Groceries" in names and "Income" in names

    # Create an account.
    acct = client.post(
        "/api/accounts",
        headers=headers,
        json={"name": "FNB Cheque", "type": "cheque", "balance": 1000},
    ).json()
    assert acct["balance"] == 1000

    # Import a CSV (signed-amount style).
    csv_data = (
        "Date,Description,Amount\n"
        "2026-06-01,Salary deposit,25000\n"
        "2026-06-02,Woolworths groceries,-850.50\n"
        "2026-06-03,Uber trip,-120\n"
        "2026-06-03,Uber trip,-120\n"  # duplicate -> should be skipped
    )
    files = {"file": ("statement.csv", io.BytesIO(csv_data.encode()), "text/csv")}
    imp = client.post(f"/api/imports/csv/{acct['id']}", headers=headers, files=files)
    assert imp.status_code == 200, imp.text
    body = imp.json()
    assert body["imported"] == 3
    assert body["duplicates"] == 1
    assert body["auto_categorized"] >= 2  # Woolworths + Uber matched by keywords

    # Balance updated: 1000 + 25000 - 850.50 - 120 = 25029.50
    acct2 = client.get("/api/accounts", headers=headers).json()[0]
    assert round(acct2["balance"], 2) == 25029.50

    # Transactions are auto-categorised.
    txns = client.get("/api/transactions", headers=headers).json()
    assert txns["total"] == 3
    groceries = next(t for t in txns["items"] if "Woolworths" in t["description"])
    assert groceries["category_id"] is not None

    # Create a budget on Groceries and check progress reflects the spend.
    groceries_cat = next(c for c in cats if c["name"] == "Groceries")
    client.post(
        "/api/budgets",
        headers=headers,
        json={"category_id": groceries_cat["id"], "amount": 3000, "period": "monthly"},
    )
    budgets = client.get("/api/budgets", headers=headers).json()
    gb = budgets[0]
    assert gb["spent"] == 850.50
    assert gb["remaining"] == 3000 - 850.50

    # Dashboard summary.
    summary = client.get("/api/analytics/summary", headers=headers).json()
    assert summary["income_this_month"] == 25000
    assert round(summary["expenses_this_month"], 2) == 970.50
    assert summary["spend_by_category"]
