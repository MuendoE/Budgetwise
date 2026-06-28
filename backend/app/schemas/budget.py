from pydantic import BaseModel, ConfigDict, Field

from app.models.budget import BudgetPeriod


class BudgetCreate(BaseModel):
    category_id: str
    amount: float = Field(gt=0)
    period: BudgetPeriod = BudgetPeriod.MONTHLY
    name: str | None = None
    currency: str = "ZAR"


class BudgetUpdate(BaseModel):
    amount: float | None = Field(default=None, gt=0)
    period: BudgetPeriod | None = None
    name: str | None = None


class BudgetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    category_id: str
    name: str | None
    amount: float
    period: BudgetPeriod
    currency: str


class BudgetProgress(BudgetOut):
    """Budget plus computed spend for the current period."""

    spent: float
    remaining: float
    percent: float
    category_name: str
