from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional


class HistoryEntryResponse(BaseModel):
    id: UUID
    request_id: str
    employee_id: str
    item_name: str
    quantity: int
    remarks: Optional[str]
    status: str
    event_type: str
    rejection_reason: Optional[str]
    reviewed_by: Optional[str]
    event_timestamp: datetime

    model_config = {"from_attributes": True}
