import uuid
from datetime import date, datetime

from pydantic import BaseModel, Field


class DirectorCreate(BaseModel):
    din: str = Field(..., min_length=1, max_length=20, description="Director Identification Number")
    name: str = Field(..., min_length=1, max_length=255)
    email: str | None = None
    appointment_date: date | None = None
    cessation_date: date | None = None


class DirectorResponse(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    din: str
    name: str
    email: str | None = None
    appointment_date: date | None = None
    cessation_date: date | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
