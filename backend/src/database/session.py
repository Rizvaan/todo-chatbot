import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlmodel import create_engine, Session
from typing import Generator
from src.config import settings

# Using the configured database URL from settings
engine = create_engine(settings.DATABASE_URL, echo=settings.DEBUG)

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session

def get_session_sync():
    """Get a synchronous database session for use in synchronous contexts."""
    return Session(engine)