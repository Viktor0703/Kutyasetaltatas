from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class VolunteerCreate(BaseModel):
    name: str
    pin: str


class VolunteerLogin(BaseModel):
    pin: str


class VolunteerResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class WalkerCreate(BaseModel):
    name: str
    phone: str
    id_number: str


class WalkerResponse(BaseModel):
    id: int
    name: str
    phone: str
    id_number: str

    class Config:
        from_attributes = True


class DogCreate(BaseModel):
    name: str
    breed: str
    kennel_number: str
    birth_date: datetime
    important_info: Optional[str] = None


class DogResponse(BaseModel):
    id: int
    name: str
    breed: str
    kennel_number: str
    birth_date: datetime
    important_info: Optional[str]
    walks_count: int = 0
    total_duration_minutes: int = 0

    class Config:
        from_attributes = True


class WalkStart(BaseModel):
    dog_id: int
    walker_id: int


class WalkEnd(BaseModel):
    dog_id: int


class WalkResponse(BaseModel):
    id: int
    dog_id: int
    walker_id: int
    volunteer_start_id: int
    start_time: datetime
    volunteer_end_id: Optional[int]
    end_time: Optional[datetime]
    duration_minutes: Optional[int]

    class Config:
        from_attributes = True
