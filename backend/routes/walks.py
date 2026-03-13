from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Walk, Dog, Walker, Volunteer
from schemas import WalkStart, WalkEnd, WalkResponse
from datetime import datetime

router = APIRouter(prefix="/walks", tags=["walks"])


@router.post("/start/{volunteer_id}", response_model=WalkResponse)
def start_walk(volunteer_id: int, walk_start: WalkStart, db: Session = Depends(get_db)):
    volunteer = db.query(Volunteer).filter(Volunteer.id == volunteer_id).first()
    if not volunteer:
        raise HTTPException(status_code=404, detail="Volunteer not found")

    dog = db.query(Dog).filter(Dog.id == walk_start.dog_id).first()
    if not dog:
        raise HTTPException(status_code=404, detail="Dog not found")

    walker = db.query(Walker).filter(Walker.id == walk_start.walker_id).first()
    if not walker:
        raise HTTPException(status_code=404, detail="Walker not found")

    existing_walk = (
        db.query(Walk)
        .filter(Walk.dog_id == walk_start.dog_id, Walk.end_time.is_(None))
        .first()
    )
    if existing_walk:
        raise HTTPException(status_code=400, detail="Dog is already on a walk")

    new_walk = Walk(
        dog_id=walk_start.dog_id,
        walker_id=walk_start.walker_id,
        volunteer_start_id=volunteer_id,
        start_time=datetime.utcnow(),
    )
    db.add(new_walk)
    db.commit()
    db.refresh(new_walk)
    return new_walk


@router.post("/end/{volunteer_id}", response_model=WalkResponse)
def end_walk(volunteer_id: int, walk_end: WalkEnd, db: Session = Depends(get_db)):
    volunteer = db.query(Volunteer).filter(Volunteer.id == volunteer_id).first()
    if not volunteer:
        raise HTTPException(status_code=404, detail="Volunteer not found")

    walk = (
        db.query(Walk)
        .filter(Walk.dog_id == walk_end.dog_id, Walk.end_time.is_(None))
        .first()
    )
    if not walk:
        raise HTTPException(status_code=404, detail="No active walk for this dog")

    walk.volunteer_end_id = volunteer_id
    walk.end_time = datetime.utcnow()
    db.commit()
    db.refresh(walk)
    return walk


@router.get("/active", response_model=list[WalkResponse])
def get_active_walks(db: Session = Depends(get_db)):
    return db.query(Walk).filter(Walk.end_time.is_(None)).all()


@router.get("/dog/{dog_id}", response_model=list[WalkResponse])
def get_dog_walks(dog_id: int, db: Session = Depends(get_db)):
    return db.query(Walk).filter(Walk.dog_id == dog_id).all()
