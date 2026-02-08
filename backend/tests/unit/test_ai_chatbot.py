import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from src.agents.todo_agent import TodoAgent
from src.services.mcp_server import (
    add_task_tool_handler,
    list_tasks_tool_handler,
    update_task_tool_handler,
    complete_task_tool_handler,
    delete_task_tool_handler
)
from src.api.chat_api import ChatRequest, ChatResponse
from sqlmodel import Session
import uuid


class TestTodoAgent:
    """Test cases for the TodoAgent class."""

    @patch('src.agents.todo_agent.OpenAI')
    def test_process_message_add_task(self, mock_openai):
        """Test processing a message that adds a task."""
        # Mock the OpenAI client and response
        mock_client = MagicMock()
        mock_openai.return_value = mock_client

        mock_completion = MagicMock()
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message = MagicMock()
        mock_completion.choices[0].message.content = "I've added the task for you."
        mock_completion.choices[0].message.tool_calls = None  # No tool calls in this example

        mock_client.chat.completions.create.return_value = mock_completion

        # Create agent instance
        agent = TodoAgent.__new__(TodoAgent)  # Create without calling __init__
        agent.client = mock_client
        agent.model = "gpt-test"
        agent.tools = []

        # Test the method
        result = agent.process_message("user123", "Add a task to buy groceries")

        # Assertions
        assert "response" in result
        assert result["response"] == "I've added the task for you."
        assert "tool_calls" in result
        assert isinstance(result["tool_calls"], list)
        mock_client.chat.completions.create.assert_called_once()

    @patch('src.agents.todo_agent.settings')
    @patch('src.agents.todo_agent.OpenAI')
    def test_init_without_api_key(self, mock_openai, mock_settings):
        """Test that initialization fails without API key."""
        mock_settings.OPENAI_API_KEY = ""

        with pytest.raises(ValueError, match="OPENAI_API_KEY environment variable is required"):
            TodoAgent()


class TestMCPServerHandlers:
    """Test cases for MCP server tool handlers."""

    @pytest.mark.asyncio
    async def test_add_task_tool_handler_success(self):
        """Test successful addition of a task."""
        # Mock parameters
        params = {
            "user_id": str(uuid.uuid4()),
            "title": "Test Task",
            "description": "Test Description"
        }

        # Mock session and service
        mock_session = MagicMock(spec=Session)
        mock_todo = MagicMock()
        mock_todo.id = uuid.uuid4()
        mock_todo.title = "Test Task"

        with patch('src.services.mcp_server.get_session') as mock_get_session, \
             patch('src.services.mcp_server.create_todo_for_user') as mock_create:

            # Create async generator mock
            async def async_gen():
                yield mock_session

            mock_get_session.return_value = async_gen()
            mock_create.return_value = mock_todo

            result = await add_task_tool_handler(params)

            assert result["success"] is True
            assert result["task_id"] == str(mock_todo.id)
            assert "added successfully" in result["message"]

    @pytest.mark.asyncio
    async def test_list_tasks_tool_handler_success(self):
        """Test successful listing of tasks."""
        user_id = str(uuid.uuid4())
        params = {"user_id": user_id}

        # Mock session and service
        mock_session = MagicMock(spec=Session)
        mock_todo = MagicMock()
        mock_todo.id = uuid.uuid4()
        mock_todo.title = "Test Task"
        mock_todo.description = "Test Description"
        mock_todo.completed = False
        mock_todo.created_at = MagicMock()
        mock_todo.created_at.isoformat.return_value = "2023-01-01T00:00:00"

        with patch('src.services.mcp_server.get_session') as mock_get_session, \
             patch('src.services.mcp_server.get_todos_by_user') as mock_get_todos:

            # Create async generator mock
            async def async_gen():
                yield mock_session

            mock_get_session.return_value = async_gen()
            mock_get_todos.return_value = [mock_todo]

            result = await list_tasks_tool_handler(params)

            assert result["success"] is True
            assert len(result["tasks"]) == 1
            assert result["tasks"][0]["title"] == "Test Task"

    @pytest.mark.asyncio
    async def test_complete_task_tool_handler_success(self):
        """Test successful completion of a task."""
        user_id = str(uuid.uuid4())
        task_id = str(uuid.uuid4())
        params = {"user_id": user_id, "task_id": task_id}

        # Mock session and service
        mock_session = MagicMock(spec=Session)
        mock_todo = MagicMock()
        mock_todo.id = uuid.uuid4()
        mock_todo.title = "Test Task"

        with patch('src.services.mcp_server.get_session') as mock_get_session, \
             patch('src.services.mcp_server.update_todo_for_user') as mock_update:

            # Create async generator mock
            async def async_gen():
                yield mock_session

            mock_get_session.return_value = async_gen()
            mock_update.return_value = mock_todo

            result = await complete_task_tool_handler(params)

            assert result["success"] is True
            assert "marked as completed" in result["message"]


class TestChatAPI:
    """Test cases for the chat API."""

    def test_chat_request_model(self):
        """Test the ChatRequest Pydantic model."""
        request = ChatRequest(
            conversation_id="test-conversation-id",
            message="Test message"
        )

        assert request.conversation_id == "test-conversation-id"
        assert request.message == "Test message"

    def test_chat_response_model(self):
        """Test the ChatResponse Pydantic model."""
        response = ChatResponse(
            conversation_id="test-conversation-id",
            response="Test response",
            tool_calls=[]
        )

        assert response.conversation_id == "test-conversation-id"
        assert response.response == "Test response"
        assert response.tool_calls == []