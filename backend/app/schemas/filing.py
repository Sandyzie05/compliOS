import uuid
from datetime import date, datetime

from pydantic import BaseModel


class FilingResponse(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    filing_type: str
    due_date: date
    status: str
    filed_date: date | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class FilingListResponse(BaseModel):
    items: list[FilingResponse]
    total: int
