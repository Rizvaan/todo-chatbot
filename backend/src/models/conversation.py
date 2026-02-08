from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional
import uuid
from sqlalchemy import Index


class ConversationBase(SQLModel):
    title: str = Field(max_length=100)


class Conversation(ConversationBase, table=True):
    __table_args__ = (
        Index('idx_conversation_user_id', 'user_id'),
        Index('idx_conversation_updated_at', 'updated_at'),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})


class ConversationCreate(ConversationBase):
    pass


class ConversationRead(ConversationBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class ConversationUpdate(SQLModel):
    title: Optional[str] = Field(default=None, max_length=100)