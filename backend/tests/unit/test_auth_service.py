import pytest
from unittest.mock import Mock
from src.services.auth_service import (
    validate_email,
    validate_password,
    get_password_hash,
    verify_password,
    authenticate_user,
    create_user,
)

# ----------------------
# Email Validation Tests
# ----------------------

def test_validate_email_valid():
    assert validate_email("user@example.com") is True

def test_validate_email_invalid():
    assert validate_email("@example.com") is False
    assert validate_email("user@") is False
    assert validate_email("userexample.com") is False

# ----------------------
# Password Validation Tests
# ----------------------

def test_validate_password_strong():
    is_valid, error_msg = validate_password("StrongPass123")
    assert is_valid is True
    assert error_msg == ""

def test_validate_password_too_short():
    is_valid, error_msg = validate_password("Short1")
    assert is_valid is False
    assert error_msg == "Password too short"

def test_validate_password_no_uppercase():
    is_valid, error_msg = validate_password("lowercase123")
    assert is_valid is False
    assert error_msg == "Password must contain an uppercase letter"

def test_validate_password_no_lowercase():
    is_valid, error_msg = validate_password("UPPERCASE123")
    assert is_valid is False
    assert error_msg == "Password must contain a lowercase letter"

def test_validate_password_no_digit():
    is_valid, error_msg = validate_password("NoDigitsHere!")
    assert is_valid is False
    assert error_msg == "Password must contain a digit"

# ----------------------
# Password Hashing Tests
# ----------------------

def test_get_password_hash_and_verify():
    password = "MySecurePass123"
    hashed = get_password_hash(password)
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPass", hashed) is False

def test_bcrypt_password_truncation_over_72_chars():
    long_password = "a" * 100
    hashed = get_password_hash(long_password)
    assert verify_password(long_password, hashed) is True

# ----------------------
# User Authentication Tests
# ----------------------

def test_authenticate_user_success():
    mock_user = Mock()
    mock_user.hashed_password = get_password_hash("ValidPass123")

    mock_session = Mock()
    mock_session.query().filter().first.return_value = mock_user

    result = authenticate_user(mock_session, "user@example.com", "ValidPass123")
    assert result == mock_user

def test_authenticate_user_wrong_password():
    mock_user = Mock()
    mock_user.hashed_password = get_password_hash("ValidPass123")

    mock_session = Mock()
    mock_session.query().filter().first.return_value = mock_user

    result = authenticate_user(mock_session, "user@example.com", "WrongPass")
    assert result is None

def test_authenticate_user_not_found():
    mock_session = Mock()
    mock_session.query().filter().first.return_value = None
    result = authenticate_user(mock_session, "nonexistent@example.com", "AnyPass")
    assert result is None

# ----------------------
# Create User Tests
# ----------------------

def test_create_user_success():
    user_create = Mock()
    user_create.email = "new@example.com"
    user_create.password = "StrongPass123"

    mock_session = Mock()
    mock_session.query().filter().first.return_value = None

    user = create_user(mock_session, user_create)
    assert user.email == user_create.email
    assert verify_password(user_create.password, user.hashed_password)

def test_create_user_duplicate_email():
    user_create = Mock()
    user_create.email = "existing@example.com"
    user_create.password = "StrongPass123"

    mock_session = Mock()
    mock_session.query().filter().first.return_value = Mock()

    with pytest.raises(ValueError, match="Email already registered"):
        create_user(mock_session, user_create)
