import pytest
import uuid
from unittest.mock import Mock, MagicMock
from sqlmodel import Session, select
from backend.src.models.todo import Todo, TodoCreate, TodoUpdate
from backend.src.models.user import User
from backend.src.services.todo_service import (
    get_todos_by_user,
    get_todo_by_id_and_user,
    create_todo_for_user,
    update_todo_for_user,
    delete_todo_for_user
)


def test_get_todos_by_user():
    """Test getting todos for a specific user."""
    # Create a mock session
    mock_session = Mock(spec=Session)

    # Create mock todos
    user_id = uuid.uuid4()
    mock_todos = [
        Todo(id=uuid.uuid4(), title="Test Todo 1", user_id=user_id),
        Todo(id=uuid.uuid4(), title="Test Todo 2", user_id=user_id)
    ]

    # Mock the query result
    mock_exec_result = Mock()
    mock_exec_result.all.return_value = mock_todos
    mock_session.exec.return_value = mock_exec_result

    # Call the function
    result = get_todos_by_user(mock_session, user_id)

    # Verify the result
    assert result == mock_todos
    mock_session.exec.assert_called_once()

    # Check that the query was called with the right filter
    call_args = mock_session.exec.call_args[0][0]  # Get the first argument to exec()
    # The query should filter by user_id


def test_get_todo_by_id_and_user_found():
    """Test getting a specific todo that exists for the user."""
    # Create a mock session
    mock_session = Mock(spec=Session)

    # Create mock todo
    todo_id = uuid.uuid4()
    user_id = uuid.uuid4()
    mock_todo = Todo(id=todo_id, title="Test Todo", user_id=user_id)

    # Mock the query result
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = mock_todo
    mock_session.exec.return_value = mock_exec_result

    # Call the function
    result = get_todo_by_id_and_user(mock_session, todo_id, user_id)

    # Verify the result
    assert result == mock_todo
    mock_session.exec.assert_called_once()


def test_get_todo_by_id_and_user_not_found():
    """Test getting a specific todo that doesn't exist for the user."""
    # Create a mock session
    mock_session = Mock(spec=Session)

    # Mock the query result to return None
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = None
    mock_session.exec.return_value = mock_exec_result

    # Call the function
    result = get_todo_by_id_and_user(mock_session, uuid.uuid4(), uuid.uuid4())

    # Verify the result
    assert result is None


def test_create_todo_for_user():
    """Test creating a todo for a specific user."""
    # Create a mock session
    mock_session = Mock(spec=Session)

    # Create todo data
    user_id = uuid.uuid4()
    todo_create = TodoCreate(title="New Todo", description="Description")

    # Mock the session methods
    mock_session.add = Mock()
    mock_session.commit = Mock()
    mock_session.refresh = Mock()

    # Call the function
    result = create_todo_for_user(mock_session, todo_create, user_id)

    # Verify the result
    assert result.title == "New Todo"
    assert result.description == "Description"
    assert result.user_id == user_id
    assert result.completed == False  # Default value
    mock_session.add.assert_called_once()
    mock_session.commit.assert_called_once()
    mock_session.refresh.assert_called_once()


def test_update_todo_for_user_found():
    """Test updating a todo that exists for the user."""
    # Create a mock session
    mock_session = Mock(spec=Session)

    # Create mock todo and update data
    todo_id = uuid.uuid4()
    user_id = uuid.uuid4()
    mock_todo = Todo(id=todo_id, title="Old Title", description="Old Description", user_id=user_id, completed=False)

    # Mock the query result for the existing todo
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = mock_todo
    mock_session.exec.return_value = mock_exec_result

    # Mock the session methods
    mock_session.add = Mock()
    mock_session.commit = Mock()
    mock_session.refresh = Mock()

    # Create update data
    todo_update = TodoUpdate(title="Updated Title", completed=True)

    # Call the function
    result = update_todo_for_user(mock_session, todo_id, todo_update, user_id)

    # Verify the result
    assert result.title == "Updated Title"
    assert result.completed == True
    mock_session.add.assert_called_once()
    mock_session.commit.assert_called_once()
    mock_session.refresh.assert_called_once()


def test_update_todo_for_user_not_found():
    """Test updating a todo that doesn't exist for the user."""
    # Create a mock session
    mock_session = Mock(spec=Session)

    # Mock the query result to return None
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = None
    mock_session.exec.return_value = mock_exec_result

    # Create update data
    todo_update = TodoUpdate(title="Updated Title", completed=True)

    # Call the function
    result = update_todo_for_user(mock_session, uuid.uuid4(), todo_update, uuid.uuid4())

    # Verify the result
    assert result is None


def test_delete_todo_for_user_found():
    """Test deleting a todo that exists for the user."""
    # Create a mock session
    mock_session = Mock(spec=Session)

    # Create mock todo
    todo_id = uuid.uuid4()
    user_id = uuid.uuid4()
    mock_todo = Todo(id=todo_id, title="Test Todo", user_id=user_id)

    # Mock the query result for the existing todo
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = mock_todo
    mock_session.exec.return_value = mock_exec_result

    # Mock the session methods
    mock_session.delete = Mock()
    mock_session.commit = Mock()

    # Call the function
    result = delete_todo_for_user(mock_session, todo_id, user_id)

    # Verify the result
    assert result is True
    mock_session.delete.assert_called_once()
    mock_session.commit.assert_called_once()


def test_delete_todo_for_user_not_found():
    """Test deleting a todo that doesn't exist for the user."""
    # Create a mock session
    mock_session = Mock(spec=Session)

    # Mock the query result to return None
    mock_exec_result = Mock()
    mock_exec_result.first.return_value = None
    mock_session.exec.return_value = mock_exec_result

    # Call the function
    result = delete_todo_for_user(mock_session, uuid.uuid4(), uuid.uuid4())

    # Verify the result
    assert result is False