import uuid
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.filing import Filing


def create_company(db: Session, cin: str, name: str, reg_date: date, risk_level: str = "low") -> Company:
    company = Company(cin=cin, name=name, reg_date=reg_date, risk_level=risk_level)
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


def get_company(db: Session, company_id: uuid.UUID) -> Company | None:
    return db.query(Company).filter(Company.id == company_id).first()


def get_company_by_cin(db: Session, cin: str) -> Company | None:
    return db.query(Company).filter(Company.cin == cin).first()


def list_companies(
    db: Session,
    risk_level: str | None = None,
    due_before: date | None = None,
    skip: int = 0,
    limit: int = 100,
) -> tuple[list[Company], int]:
    query = db.query(Company)

    if risk_level:
        query = query.filter(Company.risk_level == risk_level)

    if due_before:
        subq = select(Filing.company_id).where(Filing.due_date <= due_before).distinct()
        query = query.filter(Company.id.in_(subq))

    total = query.count()
    items = query.offset(skip).limit(limit).all()
    return items, total
