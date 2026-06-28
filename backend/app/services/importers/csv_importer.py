"""CSV bank-statement importer.

Handles the two common SA bank-export shapes:
  * a single signed `amount` column (negative = debit), or
  * separate `debit` / `credit` columns.

Column names are matched case-insensitively against a set of known aliases, so
exports from FNB, Standard Bank, Capitec, Nedbank, Absa, etc. mostly "just work".
Dates are parsed from several common formats.
"""
import csv
import io
from datetime import datetime

from app.models.mixins import TransactionType
from app.services.importers.base import ParsedTransaction

_DATE_COLS = ["date", "transaction date", "txn date", "posting date", "value date"]
_DESC_COLS = ["description", "details", "narrative", "reference", "memo", "transaction"]
_AMOUNT_COLS = ["amount", "value"]
_DEBIT_COLS = ["debit", "debit amount", "money out", "withdrawal"]
_CREDIT_COLS = ["credit", "credit amount", "money in", "deposit"]

_DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y", "%d %b %Y", "%Y/%m/%d", "%d.%m.%Y"]


def _find(header: list[str], candidates: list[str]) -> str | None:
    lowered = {h.lower().strip(): h for h in header}
    for c in candidates:
        if c in lowered:
            return lowered[c]
    return None


def _parse_date(value: str):
    value = value.strip()
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognised date format: {value!r}")


def _to_float(value: str) -> float:
    cleaned = value.replace(",", "").replace("R", "").replace(" ", "").strip()
    if cleaned in ("", "-"):
        return 0.0
    # Handle parenthesised negatives, e.g. (123.45)
    if cleaned.startswith("(") and cleaned.endswith(")"):
        cleaned = "-" + cleaned[1:-1]
    return float(cleaned)


def parse_csv(content: bytes) -> list[ParsedTransaction]:
    text = content.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("CSV has no header row")

    header = reader.fieldnames
    date_col = _find(header, _DATE_COLS)
    desc_col = _find(header, _DESC_COLS)
    amount_col = _find(header, _AMOUNT_COLS)
    debit_col = _find(header, _DEBIT_COLS)
    credit_col = _find(header, _CREDIT_COLS)

    if not date_col or not desc_col:
        raise ValueError(
            "Could not detect required columns. Need a date column "
            f"(one of {_DATE_COLS}) and a description column (one of {_DESC_COLS})."
        )
    if not amount_col and not (debit_col or credit_col):
        raise ValueError("Could not detect an amount column or debit/credit columns.")

    parsed: list[ParsedTransaction] = []
    for i, row in enumerate(reader, start=2):  # row 1 is the header
        raw_date = (row.get(date_col) or "").strip()
        description = (row.get(desc_col) or "").strip()
        if not raw_date and not description:
            continue  # skip blank lines

        txn_date = _parse_date(raw_date)

        if amount_col:
            signed = _to_float(row.get(amount_col) or "0")
            txn_type = TransactionType.CREDIT if signed >= 0 else TransactionType.DEBIT
            amount = abs(signed)
        else:
            debit = _to_float(row.get(debit_col) or "0") if debit_col else 0.0
            credit = _to_float(row.get(credit_col) or "0") if credit_col else 0.0
            if credit and not debit:
                txn_type, amount = TransactionType.CREDIT, abs(credit)
            else:
                txn_type, amount = TransactionType.DEBIT, abs(debit or credit)

        if amount == 0:
            continue

        parsed.append(
            ParsedTransaction(
                date=txn_date,
                description=description or "(no description)",
                amount=amount,
                type=txn_type,
                merchant=description or None,
                raw=dict(row),
            )
        )

    return parsed
