# src/services/auth_service.py
from passlib.context import CryptContext
import re
from sqlalchemy.orm import Session
from src.models.user import User
from src.schemas.user import UserCreate

# Passlib password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Max length for bcrypt (72 bytes)
MAX_BCRYPT_LENGTH = 72

# -------------------------
# Password Utilities
# -------------------------
def get_password_hash(password: str) -> str:
    """
    Hash a password with bcrypt, truncating to 72 bytes.
    """
    truncated_password = password.encode('utf-8')[:MAX_BCRYPT_LENGTH]
    return pwd_context.hash(truncated_password)

def verify_password(password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    """
    truncated_password = password.encode('utf-8')[:MAX_BCRYPT_LENGTH]
    return pwd_context.verify(truncated_password, hashed_password)

# -------------------------
# Password Validation
# -------------------------
def validate_password(password: str) -> bool:
    """
    Ensure password is strong enough:
    - At least 8 characters
    - At least 1 uppercase, 1 lowercase, 1 digit
    """
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    return True

# -------------------------
# Email Validation
# -------------------------
def validate_email(email: str) -> bool:
    """
    Simple regex email validation.
    """
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None

# -------------------------
# Authentication
# -------------------------
def authenticate_user(session: Session, email: str, password: str):
    """
    Authenticate user by email and password.
    """
    user = session.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

# -------------------------
# User Creation
# -------------------------
def create_user(session: Session, user_create: UserCreate):
    """
    Create a new user in the database.
    """
    hashed_password = get_password_hash(user_create.password)
    user = User(
        email=user_create.email,
        hashed_password=hashed_password,
        full_name=user_create.full_name
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
