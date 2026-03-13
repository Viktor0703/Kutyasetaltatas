from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Walker
from schemas import WalkerCreate, WalkerResponse

router = APIRouter(prefix="/walkers", tags=["walkers"])


@router.post("/", response_model=WalkerResponse)
def create_walker(walker: WalkerCreate, db: Session = Depends(get_db)):
    existing = db.query(Walker).filter(Walker.id_number == walker.id_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="ID number already exists")

    new_walker = Walker(
        name=walker.name, phone=walker.phone, id_number=walker.id_number
    )
    db.add(new_walker)
    db.commit()
    db.refresh(new_walker)
    return new_walker


@router.get("/", response_model=list[WalkerResponse])
def get_all_walkers(db: Session = Depends(get_db)):
    return db.query(Walker).all()


@router.get("/{walker_id}", response_model=WalkerResponse)
def get_walker(walker_id: int, db: Session = Depends(get_db)):
    walker = db.query(Walker).filter(Walker.id == walker_id).first()
    if not walker:
        raise HTTPException(status_code=404, detail="Walker not found")
    return walker


@router.put("/{walker_id}", response_model=WalkerResponse)
def update_walker(
    walker_id: int, walker_update: WalkerCreate, db: Session = Depends(get_db)
):
    walker = db.query(Walker).filter(Walker.id == walker_id).first()
    if not walker:
        raise HTTPException(status_code=404, detail="Walker not found")

    existing = (
        db.query(Walker)
        .filter(Walker.id_number == walker_update.id_number, Walker.id != walker_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="ID number already exists")

    walker.name = walker_update.name
    walker.phone = walker_update.phone
    walker.id_number = walker_update.id_number

    db.commit()
    db.refresh(walker)
    return walker


@router.delete("/{walker_id}")
def delete_walker(walker_id: int, db: Session = Depends(get_db)):
    walker = db.query(Walker).filter(Walker.id == walker_id).first()
    if not walker:
        raise HTTPException(status_code=404, detail="Walker not found")

    db.delete(walker)
    db.commit()
    return {"message": "Walker deleted successfully"}
