import uuid
from datetime import date

from sqlalchemy.orm import Session

from app.models.director import Director


def create_director(
    db: Session,
    company_id: uuid.UUID,
    din: str,
    name: str,
    email: str | None = None,
    appointment_date: date | None = None,
    cessation_date: date | None = None,
) -> Director:
    director = Director(
        company_id=company_id,
        din=din,
        name=name,
        email=email,
        appointment_date=appointment_date,
        cessation_date=cessation_date,
    )
    db.add(director)
    db.commit()
    db.refresh(director)
    return director


def list_directors(db: Session, company_id: uuid.UUID) -> list[Director]:
    return db.query(Director).filter(Director.company_id == company_id).all()
