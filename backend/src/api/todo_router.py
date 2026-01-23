from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel import Session
from ..database.session import get_session
from ..models.todo import Todo, TodoCreate, TodoRead, TodoUpdate
from ..services.todo_service import (
    get_todos_by_user,
    get_todo_by_id_and_user,
    create_todo_for_user,
    update_todo_for_user,
    delete_todo_for_user
)
from ..middleware.auth import require_authentication
from typing import List
import uuid

router = APIRouter()

@router.get("/", response_model=List[TodoRead])
def get_todos(request: Request, session: Session = Depends(get_session)):
    user_id = require_authentication(request)
    todos = get_todos_by_user(session, user_id)
    return todos

@router.post("/", response_model=TodoRead)
def create_todo(request: Request, todo: TodoCreate, session: Session = Depends(get_session)):
    user_id = require_authentication(request)
    db_todo = create_todo_for_user(session, todo, user_id)
    return db_todo

@router.get("/{todo_id}", response_model=TodoRead)
def get_todo(request: Request, todo_id: uuid.UUID, session: Session = Depends(get_session)):
    user_id = require_authentication(request)
    todo = get_todo_by_id_and_user(session, todo_id, user_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

@router.put("/{todo_id}", response_model=TodoRead)
def update_todo(request: Request, todo_id: uuid.UUID, todo_update: TodoUpdate, session: Session = Depends(get_session)):
    user_id = require_authentication(request)
    updated_todo = update_todo_for_user(session, todo_id, todo_update, user_id)

    if not updated_todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    return updated_todo

@router.delete("/{todo_id}")
def delete_todo(request: Request, todo_id: uuid.UUID, session: Session = Depends(get_session)):
    user_id = require_authentication(request)
    success = delete_todo_for_user(session, todo_id, user_id)

    if not success:
        raise HTTPException(status_code=404, detail="Todo not found")

    return {"message": "Todo deleted successfully"}