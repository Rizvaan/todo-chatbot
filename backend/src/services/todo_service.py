from sqlmodel import Session, select
from ..models.todo import Todo, TodoCreate, TodoUpdate
from ..models.user import User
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