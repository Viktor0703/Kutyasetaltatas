from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# DATABASE_URL environment variable-ból, vagy default SQLite
# Railway-en: postgresql://user:password@host:port/database (psycopg3 driver)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./dog_walking.db"
)

# SQLite vagy PostgreSQL engine
if "postgresql" in DATABASE_URL:
    # PostgreSQL-hez psycopg3 driver
    engine = create_engine(
        DATABASE_URL,
        echo=False,
        pool_pre_ping=True,  # Connection health check
        pool_size=10,
        max_overflow=20,
    )
else:
    # SQLite (helyi fejlesztéshez)
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
    )

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()