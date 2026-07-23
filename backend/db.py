"""Database session management (framework-light, SQLAlchemy 2.x)."""
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker

from backend.config import Config
from backend.models import Base

engine = create_engine(Config.SQLALCHEMY_DATABASE_URI, future=True)
SessionLocal = scoped_session(sessionmaker(bind=engine, autoflush=False, future=True))


def init_db():
    Base.metadata.create_all(engine)


def get_session():
    return SessionLocal()
