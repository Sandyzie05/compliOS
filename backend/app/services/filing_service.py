import uuid

from sqlalchemy.orm import Session

from app.models.filing import Filing


def list_filings(
    db: Session,
    company_id: uuid.UUID,
    status: str | None = None,
) -> list[Filing]:
    query = db.query(Filing).filter(Filing.company_id == company_id)
    if status:
        query = query.filter(Filing.status == status)
    return query.order_by(Filing.due_date).all()
