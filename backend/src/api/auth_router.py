import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from ..database.session import get_session
from ..models.user import User, UserCreate, UserRead
from ..services.auth_service import create_user, authenticate_user, create_access_token
from typing import Dict
import uuid

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/register", response_model=UserRead)
def register(user: UserCreate, session: Session = Depends(get_session)):
    logger.info(f"Register request received for email: {user.email}")

    try:
        db_user = create_user(session, user)
        logger.info(f"User registration successful for email: {user.email}")
        return db_user
    except ValueError as e:
        logger.warning(f"User registration failed for email: {user.email}, error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/login")
def login(email: str, password: str, session: Session = Depends(get_session)):
    logger.info(f"Login request received for email: {email}")

    user = authenticate_user(session, email, password)
    if not user:
        logger.warning(f"Login failed for email: {email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Create access token
    access_token = create_access_token(data={"sub": str(user.id)})

    logger.info(f"Login successful for user ID: {user.id}, email: {email}")
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": str(user.id),
        "email": user.email
    }