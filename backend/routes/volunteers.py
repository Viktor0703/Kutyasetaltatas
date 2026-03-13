from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Volunteer
from schemas import VolunteerCreate, VolunteerLogin, VolunteerResponse

router = APIRouter(prefix="/volunteers", tags=["volunteers"])


@router.post("/register", response_model=VolunteerResponse)
def register_volunteer(volunteer: VolunteerCreate, db: Session = Depends(get_db)):
    existing = db.query(Volunteer).filter(Volunteer.pin == volunteer.pin).first()
    if existing:
        raise HTTPException(status_code=400, detail="PIN already exists")

    new_volunteer = Volunteer(name=volunteer.name, pin=volunteer.pin)
    db.add(new_volunteer)
    db.commit()
    db.refresh(new_volunteer)
    return new_volunteer


@router.get("/", response_model=list[VolunteerResponse])
def get_all_volunteers(db: Session = Depends(get_db)):
    return db.query(Volunteer).all()


@router.post("/login")
def login_volunteer(login: VolunteerLogin, db: Session = Depends(get_db)):
    volunteer = db.query(Volunteer).filter(Volunteer.pin == login.pin).first()
    if not volunteer:
        raise HTTPException(status_code=401, detail="Invalid PIN")
    return {"id": volunteer.id, "name": volunteer.name, "pin": volunteer.pin}


@router.get("/{volunteer_id}", response_model=VolunteerResponse)
def get_volunteer(volunteer_id: int, db: Session = Depends(get_db)):
    volunteer = db.query(Volunteer).filter(Volunteer.id == volunteer_id).first()
    if not volunteer:
        raise HTTPException(status_code=404, detail="Volunteer not found")
    return volunteer


@router.delete("/{volunteer_id}")
def delete_volunteer(volunteer_id: int, db: Session = Depends(get_db)):
    volunteer = db.query(Volunteer).filter(Volunteer.id == volunteer_id).first()
    if not volunteer:
        raise HTTPException(status_code=404, detail="Volunteer not found")

    db.delete(volunteer)
    db.commit()
    return {"message": "Volunteer deleted successfully"}
