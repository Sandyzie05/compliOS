import uuid
from datetime import date

from sqlalchemy.orm import Session

from app.models.filing import Filing
from app.models.workflow import WorkflowEvent


def create_event_workflow(
    db: Session,
    company_id: uuid.UUID,
    filing_type: str,
    triggered_by: str,
    due_date: date,
) -> tuple[Filing, WorkflowEvent]:
    """Create a filing and its associated event-based workflow in a single transaction."""
    filing = Filing(
        company_id=company_id,
        filing_type=filing_type,
        due_date=due_date,
        status="pending",
    )
    db.add(filing)
    db.flush()  # Obtain filing.id without committing

    workflow = WorkflowEvent(
        company_id=company_id,
        filing_id=filing.id,
        workflow_type="event_based",
        triggered_by=triggered_by,
        due_date=due_date,
        status="pending",
    )
    db.add(workflow)
    db.commit()
    db.refresh(filing)
    db.refresh(workflow)
    return filing, workflow
