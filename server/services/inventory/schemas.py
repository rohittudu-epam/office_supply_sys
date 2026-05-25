from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional


class CreateInventoryItem(BaseModel):
    item_name: str = Field(min_length=1, max_length=200)
    quantity: int = Field(ge=0)


class UpdateInventoryItem(BaseModel):
    quantity: Optional[int] = Field(default=None, ge=0)


class InventoryItemResponse(BaseModel):
    id: UUID
    item_name: str
    quantity: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
