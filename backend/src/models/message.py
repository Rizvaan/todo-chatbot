from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
import uuid
from sqlalchemy import Index


class MessageBase(SQLModel):
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id")
    role: str = Field()
    content: str = Field()


from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
import uuid
from sqlalchemy import Index, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB


class MessageBase(SQLModel):
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id")
    role: str = Field()
    content: str = Field()


class Message(MessageBase, table=True):
    __table_args__ = (
        Index('idx_message_conversation_id', 'conversation_id'),
        Index('idx_message_role', 'role'),
        Index('idx_message_created_at', 'created_at'),
        CheckConstraint("role IN ('user', 'assistant', 'system')", name='check_message_role')
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    tool_calls: Optional[Dict[str, Any]] = Field(default=None, sa_type=JSONB, nullable=True)
    tool_call_results: Optional[Dict[str, Any]] = Field(default=None, sa_type=JSONB, nullable=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class MessageCreate(MessageBase):
    pass


class MessageRead(MessageBase):
    id: uuid.UUID
    created_at: datetime
    tool_calls: Optional[Dict[str, Any]]
    tool_call_results: Optional[Dict[str, Any]]


class MessageUpdate(SQLModel):
    content: Optional[str] = Field(default=None)
    tool_calls: Optional[Dict[str, Any]] = Field(default=None)
    tool_call_results: Optional[Dict[str, Any]] = Field(default=None)