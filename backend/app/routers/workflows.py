import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.filing import FilingListResponse, FilingResponse
from app.schemas.workflow import WorkflowCreateResponse, WorkflowEventCreate, WorkflowEventResponse
from app.services import company_service, filing_service, workflow_service

router = APIRouter(prefix="/api/companies/{company_id}", tags=["workflows"])


@router.post("/workflows/event", response_model=WorkflowCreateResponse, status_code=201)
def create_event_workflow(company_id: uuid.UUID, data: WorkflowEventCreate, db: Session = Depends(get_db)):
    company = company_service.get_company(db, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    filing, workflow = workflow_service.create_event_workflow(
        db,
        company_id=company_id,
        filing_type=data.type,
        triggered_by=data.triggered_by,
        due_date=data.due_date,
    )

    return WorkflowCreateResponse(
        filing=FilingResponse.model_validate(filing),
        workflow_event=WorkflowEventResponse.model_validate(workflow),
    )


@router.get("/filings", response_model=FilingListResponse)
def list_filings(
    company_id: uuid.UUID,
    status: str | None = Query(None, description="Filter by filing status"),
    db: Session = Depends(get_db),
):
    company = company_service.get_company(db, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    items = filing_service.list_filings(db, company_id, status=status)
    return FilingListResponse(items=items, total=len(items))
