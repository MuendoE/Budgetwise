"""Transaction import endpoints. CSV today; the same response shape will serve
aggregator-triggered syncs later."""
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Account, User
from app.models.mixins import DataSource
from app.services.importers.base import persist_transactions
from app.services.importers.csv_importer import parse_csv

router = APIRouter(prefix="/imports", tags=["imports"])


class ImportResponse(BaseModel):
    imported: int
    duplicates: int
    auto_categorized: int
    errors: list[str]


@router.post("/csv/{account_id}", response_model=ImportResponse)
async def import_csv(
    account_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    account = db.get(Account, account_id)
    if not account or account.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Account not found")

    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Please upload a .csv file")

    content = await file.read()
    try:
        parsed = parse_csv(content)
    except ValueError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

    if not parsed:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "No transactions could be parsed from the file.",
        )

    result = persist_transactions(db, user.id, account, parsed, DataSource.CSV)
    return ImportResponse(
        imported=result.imported,
        duplicates=result.duplicates,
        auto_categorized=result.auto_categorized,
        errors=result.errors,
    )
