
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# SQLite database file
DATABASE_PATH = PROJECT_ROOT / "output" / "payment_reconciliation.db"

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

# SQLAlchemy database URL
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"


# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False
)


# Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Base class for database models
class Base(DeclarativeBase):
    pass


# Database session dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def create_tables():
    from backend.database import models

    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")