from sqlmodel import Session, select
from ..models.todo import Todo, TodoCreate, TodoUpdate
from ..models.user import User
from ..models.conversation import Conversation
from ..models.message import Message
from typing import List, Optional
import uuid

def get_todos_by_user(session: Session, user_id: uuid.UUID) -> List[Todo]:
    """Get all todos for a specific user"""
    statement = select(Todo).where(Todo.user_id == user_id)
    return session.exec(statement).all()

def get_todo_by_id_and_user(session: Session, todo_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Todo]:
    """Get a specific todo by ID for a specific user"""
    statement = select(Todo).where(Todo.id == todo_id, Todo.user_id == user_id)
    return session.exec(statement).first()

def create_todo_for_user(session: Session, todo: TodoCreate, user_id: uuid.UUID) -> Todo:
    """Create a todo for a specific user"""
    db_todo = Todo.model_validate(todo.model_dump(), update={"user_id": user_id})
    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return db_todo

def update_todo_for_user(session: Session, todo_id: uuid.UUID, todo_update: TodoUpdate, user_id: uuid.UUID) -> Optional[Todo]:
    """Update a todo for a specific user"""
    db_todo = get_todo_by_id_and_user(session, todo_id, user_id)

    if not db_todo:
        return None

    # Update the todo with provided fields
    todo_data = todo_update.model_dump(exclude_unset=True)
    for field, value in todo_data.items():
        setattr(db_todo, field, value)

    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return db_todo

def delete_todo_for_user(session: Session, todo_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    """Delete a todo for a specific user"""
    db_todo = get_todo_by_id_and_user(session, todo_id, user_id)

    if not db_todo:
        return False

    session.delete(db_todo)
    session.commit()
    return True

def get_conversation_by_id_and_user(session: Session, conversation_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Conversation]:
    """Get a specific conversation by ID for a specific user"""
    statement = select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == user_id)
    return session.exec(statement).first()

def get_conversations_by_user(session: Session, user_id: uuid.UUID) -> List[Conversation]:
    """Get all conversations for a specific user"""
    statement = select(Conversation).where(Conversation.user_id == user_id)
    return session.exec(statement).all()

def get_messages_by_conversation(session: Session, conversation_id: uuid.UUID) -> List[Message]:
    """Get all messages for a specific conversation"""
    statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at)
    return session.exec(statement).all()

def create_conversation_for_user(session: Session, title: str, user_id: uuid.UUID) -> Conversation:
    """Create a new conversation for a specific user"""
    from ..models.conversation import ConversationCreate
    conversation_create = ConversationCreate(title=title)
    db_conversation = Conversation.model_validate(
        conversation_create.model_dump(),
        update={"user_id": user_id}
    )
    session.add(db_conversation)
    session.commit()
    session.refresh(db_conversation)
    return db_conversation

def create_message_for_conversation(session: Session, role: str, content: str, conversation_id: uuid.UUID,
                                 tool_calls: Optional[dict] = None, tool_call_results: Optional[dict] = None) -> Message:
    """Create a new message in a specific conversation"""
    from ..models.message import MessageCreate
    message_create = MessageCreate(
        conversation_id=conversation_id,
        role=role,
        content=content
    )
    db_message = Message.model_validate(
        message_create.model_dump(),
        update={
            "tool_calls": tool_calls,
            "tool_call_results": tool_call_results
        }
    )
    session.add(db_message)
    session.commit()
    session.refresh(db_message)
    return db_message