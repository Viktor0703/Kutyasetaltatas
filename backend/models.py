from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Volunteer(Base):
    __tablename__ = "volunteers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    pin = Column(String(5), unique=True, index=True)

    walks_started = relationship(
        "Walk", foreign_keys="Walk.volunteer_start_id", back_populates="volunteer_start"
    )
    walks_ended = relationship(
        "Walk", foreign_keys="Walk.volunteer_end_id", back_populates="volunteer_end"
    )


class Walker(Base):
    __tablename__ = "walkers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String)
    id_number = Column(String, unique=True, index=True)

    walks = relationship("Walk", back_populates="walker")


class Dog(Base):
    __tablename__ = "dogs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    breed = Column(String)
    kennel_number = Column(String)
    birth_date = Column(DateTime)
    important_info = Column(String, nullable=True)

    walks = relationship("Walk", back_populates="dog")


class Walk(Base):
    __tablename__ = "walks"

    id = Column(Integer, primary_key=True, index=True)
    dog_id = Column(Integer, ForeignKey("dogs.id"))
    walker_id = Column(Integer, ForeignKey("walkers.id"))
    volunteer_start_id = Column(Integer, ForeignKey("volunteers.id"))
    start_time = Column(DateTime, default=datetime.utcnow)
    volunteer_end_id = Column(Integer, ForeignKey("volunteers.id"), nullable=True)
    end_time = Column(DateTime, nullable=True)

    dog = relationship("Dog", back_populates="walks")
    walker = relationship("Walker", back_populates="walks")
    volunteer_start = relationship(
        "Volunteer", foreign_keys=[volunteer_start_id], back_populates="walks_started"
    )
    volunteer_end = relationship(
        "Volunteer", foreign_keys=[volunteer_end_id], back_populates="walks_ended"
    )

    @property
    def duration_minutes(self):
        if self.end_time:
            delta = self.end_time - self.start_time
            return int(delta.total_seconds() / 60)
        return None
