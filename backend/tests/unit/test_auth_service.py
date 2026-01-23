import pytest
from unittest.mock import Mock, patch
from sqlmodel import Session, select
from backend.src.models.user import User
from backend.src.services.auth_service import (
    validate_email, validate_password, get_password_hash,
    verify_password, authenticate_user, create_user
)
from backend.src.services.auth_service import pwd_context


def test_validate_email_valid():
    """Test that valid emails are accepted."""
    assert validate_email("user@example.com") == True
    assert validate_email("test.user+tag@domain.co.uk") == True
    assert validate_email("user123@test-domain.org") == True


def test_validate_email_invalid():
    """Test that invalid emails are rejected."""
    assert validate_email("invalid-email") == False
    assert validate_email("@example.com") == False
    assert validate_email("user@") == False
    assert validate_email("") == False
    assert validate_email("user@.com") == False


def test_validate_password_strong():
    """Test that strong passwords are accepted."""
    is_valid, error_msg = validate_password("StrongPass123")
    assert is_valid == True
    assert error_msg == ""


def test_validate_password_too_short():
    """Test that short passwords are rejected."""
    is_valid, error_msg = validate_password("Short1")
    assert is_valid == False
    assert "at least 8 characters" in error_msg


def test_validate_password_no_uppercase():
    """Test that passwords without uppercase are rejected."""
    is_valid, error_msg = validate_password("alllowercase123")
    assert is_valid == False
    assert "uppercase letter" in error_msg


def test_validate_password_no_lowercase():
    """Test that passwords without lowercase are rejected."""
    is_valid, error_msg = validate_password("ALLUPPERCASE123")
    assert is_valid == False
    assert "lowercase letter" in error_msg


def test_validate_password_no_digit():
    """Test that passwords without digits are rejected."""
    is_valid, error_msg = validate_password("NoDigitsHere!")
    assert is_valid == False
    assert "digit" in error_msg


def test_get_password_hash():
    """Test that password hashing works."""
    password = "test_password"
    hashed = get_password_hash(password)

    # Verify the hash is different from the original
    assert hashed != password

    # Verify the hash can be verified
    assert verify_password(password, hashed)


def test_verify_password_correct():
    """Test that correct passwords verify successfully."""
    password = "test_password"
    hashed = get_password_hash(password)

    assert verify_password(password, hashed) == True


def test_verify_password_incorrect():
    """Test that incorrect passwords fail verification."""
    password = "test_password"
    wrong_password = "wrong_password"
    hashed = get_password_hash(password)

    assert verify_password(wrong_password, hashed) == False


def test_authenticate_user_success():
    """Test successful user authentication."""
    # Create a mock session and user
    mock_session = Mock(spec=Session)
    mock_user = User(id=1, email="test@example.com", password_hash=get_password_hash("valid_password"))

    # Mock the query result
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = mock_user
    mock_session.exec.return_value = mock_exec_result

    # Authenticate
    result = authenticate_user(mock_session, "test@example.com", "valid_password")

    # Verify the result
    assert result == mock_user
    mock_session.exec.assert_called_once()


def test_authenticate_user_wrong_password():
    """Test authentication failure with wrong password."""
    # Create a mock session and user
    mock_session = Mock(spec=Session)
    mock_user = User(id=1, email="test@example.com", password_hash=get_password_hash("valid_password"))

    # Mock the query result
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = mock_user
    mock_session.exec.return_value = mock_exec_result

    # Authenticate with wrong password
    result = authenticate_user(mock_session, "test@example.com", "wrong_password")

    # Verify the result
    assert result is None


def test_authenticate_user_not_found():
    """Test authentication failure when user doesn't exist."""
    # Create a mock session
    mock_session = Mock(spec=Session)

    # Mock the query result to return None
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = None
    mock_session.exec.return_value = mock_exec_result

    # Authenticate
    result = authenticate_user(mock_session, "nonexistent@example.com", "any_password")

    # Verify the result
    assert result is None


def test_create_user_success():
    """Test successful user creation."""
    from backend.src.models.user import UserCreate

    # Create a mock session
    mock_session = Mock(spec=Session)

    # Create user data
    user_create = UserCreate(email="newuser@example.com", password="ValidPass123")

    # Mock the query result for checking existing user
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = None
    mock_session.exec.return_value = mock_exec_result

    # Mock the session methods
    mock_session.add = Mock()
    mock_session.commit = Mock()
    mock_session.refresh = Mock()

    # Create the user
    result = create_user(mock_session, user_create)

    # Verify the result
    assert result.email == "newuser@example.com"
    assert result.password_hash is not None
    mock_session.add.assert_called_once()
    mock_session.commit.assert_called_once()


def test_create_user_duplicate_email():
    """Test user creation failure with duplicate email."""
    from backend.src.models.user import UserCreate

    # Create a mock session
    mock_session = Mock(spec=Session)

    # Create user data
    user_create = UserCreate(email="existing@example.com", password="ValidPass123")

    # Mock the query result to return an existing user
    existing_user = User(id=1, email="existing@example.com", password_hash="hash")
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = existing_user
    mock_session.exec.return_value = mock_exec_result

    # Attempt to create the user - should raise ValueError
    with pytest.raises(ValueError, match="Email already registered"):
        create_user(mock_session, user_create)