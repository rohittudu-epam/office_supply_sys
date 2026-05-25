from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional


class CreateRequest(BaseModel):
    item_name: str = Field(min_length=1, max_length=200)
    quantity: int = Field(gt=0)
    remarks: Optional[str] = None


class ApproveRejectRequest(BaseModel):
    action: str = Field(pattern="^(approve|reject)$")
    rejection_reason: Optional[str] = None


class SupplyRequestResponse(BaseModel):
    id: UUID
    employee_id: UUID
    item_name: str
    quantity: int
    remarks: Optional[str]
    status: str
    rejection_reason: Optional[str]
    reviewed_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
