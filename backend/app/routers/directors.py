import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.director import DirectorCreate, DirectorResponse
from app.services import company_service, director_service

router = APIRouter(prefix="/api/companies/{company_id}/directors", tags=["directors"])


@router.post("", response_model=DirectorResponse, status_code=201)
def create_director(company_id: uuid.UUID, data: DirectorCreate, db: Session = Depends(get_db)):
    company = company_service.get_company(db, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    return director_service.create_director(
        db,
        company_id=company_id,
        din=data.din,
        name=data.name,
        email=data.email,
        appointment_date=data.appointment_date,
        cessation_date=data.cessation_date,
    )


@router.get("", response_model=list[DirectorResponse])
def list_directors(company_id: uuid.UUID, db: Session = Depends(get_db)):
    company = company_service.get_company(db, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    return director_service.list_directors(db, company_id)
