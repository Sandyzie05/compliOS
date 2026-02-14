import uuid
from datetime import date, datetime

from pydantic import BaseModel, Field


class CompanyCreate(BaseModel):
    cin: str = Field(..., min_length=1, max_length=50, description="Corporate Identification Number")
    name: str = Field(..., min_length=1, max_length=255)
    reg_date: date = Field(..., description="Registration / incorporation date")
    risk_level: str = Field(default="low", pattern="^(low|medium|high)$")


class CompanyResponse(BaseModel):
    id: uuid.UUID
    cin: str
    name: str
    reg_date: date
    risk_level: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CompanyListResponse(BaseModel):
    items: list[CompanyResponse]
    total: int
