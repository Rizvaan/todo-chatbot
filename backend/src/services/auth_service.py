import logging
from sqlmodel import Session, select
from ..models.user import User, UserCreate
from passlib.context import CryptContext
from typing import Optional
import uuid
import re
from datetime import datetime, timedelta
from jose import JWTError, jwt
from ..config import settings

# Configure logger
logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password: str) -> tuple[bool, str]:
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"

    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter"

    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter"

    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit"

    return True, ""

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    """Verify JWT token and return payload"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

def authenticate_user(session: Session, email: str, password: str) -> Optional[User]:
    logger.info(f"Attempting authentication for email: {email}")

    # Validate email format
    if not validate_email(email):
        logger.warning(f"Invalid email format attempted: {email}")
        return None

    statement = select(User).where(User.email == email)
    user = session.exec(statement).first()
    if not user:
        logger.warning(f"Authentication failed - user not found: {email}")
        return None

    if not verify_password(password, user.password_hash):
        logger.warning(f"Authentication failed - invalid password for user: {email}")
        return None

    logger.info(f"Successfully authenticated user: {email} (ID: {user.id})")
    return user

def create_user(session: Session, user_create: UserCreate) -> User:
    logger.info(f"Creating new user with email: {user_create.email}")

    # Validate email
    if not validate_email(user_create.email):
        logger.warning(f"Attempt to create user with invalid email format: {user_create.email}")
        raise ValueError("Invalid email format")

    # Validate password
    is_valid, error_msg = validate_password(user_create.password)
    if not is_valid:
        logger.warning(f"Attempt to create user with weak password: {user_create.email}, error: {error_msg}")
        raise ValueError(error_msg)

    # Check if user already exists
    existing_user = session.exec(
        select(User).where(User.email == user_create.email)
    ).first()

    if existing_user:
        logger.warning(f"Attempt to create user with already registered email: {user_create.email}")
        raise ValueError("Email already registered")

    hashed_password = get_password_hash(user_create.password)
    db_user = User(
        email=user_create.email,
        password_hash=hashed_password
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    logger.info(f"Successfully created user with ID: {db_user.id}, email: {user_create.email}")
    return db_user