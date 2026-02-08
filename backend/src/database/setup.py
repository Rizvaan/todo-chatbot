import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlmodel import SQLModel, create_engine
from src.config import settings
from src.models.user import User
from src.models.todo import Todo
from src.models.conversation import Conversation
from src.models.message import Message

def create_db_and_tables():
    """Create database tables for the application."""
    engine = create_engine(settings.DATABASE_URL, echo=True)

    # Create all tables
    SQLModel.metadata.create_all(engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    create_db_and_tables()