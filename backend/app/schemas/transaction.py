from datetime import date as date_cls

from pydantic import BaseModel, ConfigDict, Field

from app.models.mixins import TransactionType


class TransactionCreate(BaseModel):
    account_id: str
    amount: float = Field(gt=0, description="Always positive; direction set by `type`")
    type: TransactionType
    date: date_cls
    description: str = Field(min_length=1, max_length=512)
    merchant: str | None = None
    category_id: str | None = None
    notes: str | None = None
    is_transfer: bool = False


class TransactionUpdate(BaseModel):
    amount: float | None = Field(default=None, gt=0)
    type: TransactionType | None = None
    date: date_cls | None = None
    description: str | None = Field(default=None, max_length=512)
    merchant: str | None = None
    category_id: str | None = None
    notes: str | None = None
    is_transfer: bool | None = None


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    account_id: str
    category_id: str | None
    amount: float
    type: TransactionType
    currency: str
    date: date_cls
    description: str
    merchant: str | None
    notes: str | None
    is_transfer: bool
    pending: bool
    source: str


class TransactionList(BaseModel):
    items: list[TransactionOut]
    total: int
    limit: int
    offset: int
