import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.company import CompanyCreate, CompanyListResponse, CompanyResponse
from app.services import company_service

router = APIRouter(prefix="/api/companies", tags=["companies"])


@router.post("", response_model=CompanyResponse, status_code=201)
def create_company(data: CompanyCreate, db: Session = Depends(get_db)):
    existing = company_service.get_company_by_cin(db, data.cin)
    if existing:
        raise HTTPException(status_code=409, detail="Company with this CIN already exists")

    return company_service.create_company(
        db,
        cin=data.cin,
        name=data.name,
        reg_date=data.reg_date,
        risk_level=data.risk_level,
    )


@router.get("", response_model=CompanyListResponse)
def list_companies(
    risk: str | None = Query(None, pattern="^(low|medium|high)$", description="Filter by risk level"),
    due_before: date | None = Query(None, description="Filter companies with filings due before this date"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
):
    items, total = company_service.list_companies(
        db,
        risk_level=risk,
        due_before=due_before,
        skip=skip,
        limit=limit,
    )
    return CompanyListResponse(items=items, total=total)


@router.get("/{company_id}", response_model=CompanyResponse)
def get_company(company_id: uuid.UUID, db: Session = Depends(get_db)):
    company = company_service.get_company(db, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company
