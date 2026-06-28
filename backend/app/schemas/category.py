from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    parent_id: str | None = None
    icon: str | None = None
    color: str | None = None
    is_income: bool = False


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    parent_id: str | None = None
    icon: str | None = None
    color: str | None = None


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    parent_id: str | None
    icon: str | None
    color: str | None
    is_income: bool
    is_system: bool
