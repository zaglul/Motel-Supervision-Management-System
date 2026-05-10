"""Database engine, session factory, and Base model."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_session():
    """Return a new SQLAlchemy session. Caller is responsible for closing."""
    return SessionLocal()


def init_db():
    """Create all tables if they do not exist (used during initial setup)."""
    from app.models import (  # noqa: F401  – import so Base sees all metadata
        room, guest, reservation, payment, staff,
        housekeeping, laundry, inventory, maintenance, candidate
    )
    Base.metadata.create_all(bind=engine)
