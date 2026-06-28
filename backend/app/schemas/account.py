from pydantic import BaseModel, ConfigDict, Field

from app.models.mixins import AccountType


class AccountCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    type: AccountType = AccountType.CHEQUE
    institution: str | None = None
    currency: str = "ZAR"
    balance: float = 0


class AccountUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=255)
    type: AccountType | None = None
    institution: str | None = None


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    type: AccountType
    institution: str | None
    currency: str
    balance: float
    source: str
