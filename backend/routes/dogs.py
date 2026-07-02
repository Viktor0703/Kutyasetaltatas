from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Dog, Walk
from schemas import DogCreate, DogResponse
from datetime import datetime, date

router = APIRouter(prefix="/dogs", tags=["dogs"])


@router.post("/", response_model=DogResponse)
def create_dog(dog: DogCreate, db: Session = Depends(get_db)):
    new_dog = Dog(
        name=dog.name,
        breed=dog.breed,
        kennel_number=dog.kennel_number,
        birth_date=dog.birth_date,
        important_info=dog.important_info,
    )
    db.add(new_dog)
    db.commit()
    db.refresh(new_dog)
    return format_dog_response(new_dog, db)


@router.get("/", response_model=list[DogResponse])
def get_all_dogs(db: Session = Depends(get_db)):
    dogs = db.query(Dog).all()
    return [format_dog_response(dog, db) for dog in dogs]


@router.get("/{dog_id}", response_model=DogResponse)
def get_dog(dog_id: int, db: Session = Depends(get_db)):
    dog = db.query(Dog).filter(Dog.id == dog_id).first()
    if not dog:
        raise HTTPException(status_code=404, detail="Dog not found")
    return format_dog_response(dog, db)


@router.put("/{dog_id}", response_model=DogResponse)
def update_dog(dog_id: int, dog_update: DogCreate, db: Session = Depends(get_db)):
    dog = db.query(Dog).filter(Dog.id == dog_id).first()
    if not dog:
        raise HTTPException(status_code=404, detail="Dog not found")

    dog.name = dog_update.name
    dog.breed = dog_update.breed
    dog.kennel_number = dog_update.kennel_number
    dog.birth_date = dog_update.birth_date
    dog.important_info = dog_update.important_info

    db.commit()
    db.refresh(dog)
    return format_dog_response(dog, db)


@router.delete("/{dog_id}")
def delete_dog(dog_id: int, db: Session = Depends(get_db)):
    dog = db.query(Dog).filter(Dog.id == dog_id).first()
    if not dog:
        raise HTTPException(status_code=404, detail="Dog not found")

    db.delete(dog)
    db.commit()
    return {"message": "Dog deleted successfully"}


def format_dog_response(dog: Dog, db: Session) -> DogResponse:
    today = date.today()
    # Only count today's walks
    walks = db.query(Walk).filter(
        Walk.dog_id == dog.id,
        Walk.start_time >= datetime.combine(today, datetime.min.time()),
        Walk.start_time < datetime.combine(today, datetime.max.time())
    ).all()
    walks_count = len(walks)
    total_duration = sum(w.duration_minutes for w in walks if w.duration_minutes)

    return DogResponse(
        id=dog.id,
        name=dog.name,
        breed=dog.breed,
        kennel_number=dog.kennel_number,
        birth_date=dog.birth_date,
        important_info=dog.important_info,
        walks_count=walks_count,
        total_duration_minutes=total_duration,
    )
