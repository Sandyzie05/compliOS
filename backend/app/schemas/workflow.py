import uuid
from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schemas.filing import FilingResponse


class WorkflowEventCreate(BaseModel):
    type: str = Field(..., min_length=1, max_length=50, description="Filing type, e.g. AOC-4, MGT-7")
    triggered_by: str = Field(..., min_length=1, max_length=255)
    due_date: date


class WorkflowEventResponse(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    filing_id: uuid.UUID | None = None
    workflow_type: str
    triggered_by: str
    due_date: date
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class WorkflowCreateResponse(BaseModel):
    filing: FilingResponse
    workflow_event: WorkflowEventResponse
