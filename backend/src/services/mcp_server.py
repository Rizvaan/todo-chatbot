import asyncio
import json
from typing import Any, Dict
import uuid
import logging

# Try to import the real MCP server, fall back to mock if not available
try:
    from python_mcp.server import MCPServer
    from python_mcp.types import Tool, InputSchema, OutputSchema
    print("SUCCESS: Real MCP Server imported successfully")
except ImportError:
    print("WARNING: MCP Server package not available, using mock server for development")

    # Define mock classes to prevent import errors
    class MCPServer:
        def __init__(self):
            self.tools = []

        def register_tool(self, tool):
            self.tools.append(tool)

    class Tool:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

    class InputSchema:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

    class OutputSchema:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

from sqlmodel import Session
from ..database.session import get_session
from ..models.todo import TodoCreate
from ..services.todo_service import create_todo_for_user
from ..config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def get_db_session():
    """Get a database session for the MCP server"""
    # Get the session from the dependency
    session_gen = get_session()
    session = await session_gen.__anext__()
    return session

async def add_task_tool_handler(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handler for the add_task MCP tool.

    Expected params:
    - user_id: UUID of the user
    - title: Title of the task
    - description: Optional description of the task
    - due_date: Optional due date for the task
    """
    try:
        # Get a fresh database session for this operation
        session_gen = get_session()
        session = await session_gen.__anext__()

        # Extract parameters
        user_id_str = params.get("user_id")
        title = params.get("title")
        description = params.get("description", "")

        if not user_id_str or not title:
            raise ValueError("user_id and title are required parameters")

        user_id = uuid.UUID(user_id_str)

        # Create the todo
        todo_create = TodoCreate(title=title, description=description, completed=False)
        created_todo = create_todo_for_user(session, todo_create, user_id)

        logger.info(f"Successfully added task: {created_todo.title} for user: {user_id}")

        return {
            "success": True,
            "task_id": str(created_todo.id),
            "message": f"Task '{created_todo.title}' added successfully"
        }
    except Exception as e:
        logger.error(f"Error in add_task_tool_handler: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        # Close the session
        try:
            await session_gen.aclose()
        except:
            pass  # Session already closed

async def list_tasks_tool_handler(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handler for the list_tasks MCP tool.

    Expected params:
    - user_id: UUID of the user
    """
    try:
        # Get a fresh database session for this operation
        session_gen = get_session()
        session = await session_gen.__anext__()

        user_id_str = params.get("user_id")

        if not user_id_str:
            raise ValueError("user_id is a required parameter")

        user_id = uuid.UUID(user_id_str)

        # Import here to avoid circular imports
        from ..services.todo_service import get_todos_by_user
        todos = get_todos_by_user(session, user_id)

        logger.info(f"Retrieved {len(todos)} tasks for user: {user_id}")

        return {
            "success": True,
            "tasks": [
                {
                    "id": str(todo.id),
                    "title": todo.title,
                    "description": todo.description,
                    "completed": todo.completed,
                    "created_at": todo.created_at.isoformat() if todo.created_at else None
                } for todo in todos
            ]
        }
    except Exception as e:
        logger.error(f"Error in list_tasks_tool_handler: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        # Close the session
        try:
            await session_gen.aclose()
        except:
            pass  # Session already closed

async def update_task_tool_handler(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handler for the update_task MCP tool.

    Expected params:
    - user_id: UUID of the user
    - task_id: UUID of the task to update
    - title: New title (optional)
    - description: New description (optional)
    - completed: New completed status (optional)
    """
    try:
        # Get a fresh database session for this operation
        session_gen = get_session()
        session = await session_gen.__anext__()

        user_id_str = params.get("user_id")
        task_id_str = params.get("task_id")

        if not user_id_str or not task_id_str:
            raise ValueError("user_id and task_id are required parameters")

        user_id = uuid.UUID(user_id_str)
        task_id = uuid.UUID(task_id_str)

        # Prepare update data
        from ..models.todo import TodoUpdate
        update_data = {}

        if "title" in params and params["title"] is not None:
            update_data["title"] = params["title"]
        if "description" in params and params["description"] is not None:
            update_data["description"] = params["description"]
        if "completed" in params and params["completed"] is not None:
            update_data["completed"] = params["completed"]

        todo_update = TodoUpdate(**update_data)

        # Import here to avoid circular imports
        from ..services.todo_service import update_todo_for_user
        updated_todo = update_todo_for_user(session, task_id, todo_update, user_id)

        if updated_todo:
            logger.info(f"Successfully updated task: {task_id} for user: {user_id}")
            return {
                "success": True,
                "task_id": str(updated_todo.id),
                "message": f"Task '{updated_todo.title}' updated successfully"
            }
        else:
            return {
                "success": False,
                "error": "Task not found or user not authorized"
            }
    except Exception as e:
        logger.error(f"Error in update_task_tool_handler: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        # Close the session
        try:
            await session_gen.aclose()
        except:
            pass  # Session already closed

async def complete_task_tool_handler(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handler for the complete_task MCP tool.

    Expected params:
    - user_id: UUID of the user
    - task_id: UUID of the task to complete
    """
    try:
        # Get a fresh database session for this operation
        session_gen = get_session()
        session = await session_gen.__anext__()

        user_id_str = params.get("user_id")
        task_id_str = params.get("task_id")

        if not user_id_str or not task_id_str:
            raise ValueError("user_id and task_id are required parameters")

        user_id = uuid.UUID(user_id_str)
        task_id = uuid.UUID(task_id_str)

        # Import here to avoid circular imports
        from ..models.todo import TodoUpdate
        from ..services.todo_service import update_todo_for_user

        # Update task to mark as completed
        todo_update = TodoUpdate(completed=True)
        updated_todo = update_todo_for_user(session, task_id, todo_update, user_id)

        if updated_todo:
            logger.info(f"Successfully completed task: {task_id} for user: {user_id}")
            return {
                "success": True,
                "task_id": str(updated_todo.id),
                "message": f"Task '{updated_todo.title}' marked as completed"
            }
        else:
            return {
                "success": False,
                "error": "Task not found or user not authorized"
            }
    except Exception as e:
        logger.error(f"Error in complete_task_tool_handler: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        # Close the session
        try:
            await session_gen.aclose()
        except:
            pass  # Session already closed

async def delete_task_tool_handler(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handler for the delete_task MCP tool.

    Expected params:
    - user_id: UUID of the user
    - task_id: UUID of the task to delete
    """
    try:
        # Get a fresh database session for this operation
        session_gen = get_session()
        session = await session_gen.__anext__()

        user_id_str = params.get("user_id")
        task_id_str = params.get("task_id")

        if not user_id_str or not task_id_str:
            raise ValueError("user_id and task_id are required parameters")

        user_id = uuid.UUID(user_id_str)
        task_id = uuid.UUID(task_id_str)

        # Import here to avoid circular imports
        from ..services.todo_service import delete_todo_for_user
        success = delete_todo_for_user(session, task_id, user_id)

        if success:
            logger.info(f"Successfully deleted task: {task_id} for user: {user_id}")
            return {
                "success": True,
                "message": "Task deleted successfully"
            }
        else:
            return {
                "success": False,
                "error": "Task not found or user not authorized"
            }
    except Exception as e:
        logger.error(f"Error in delete_task_tool_handler: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        # Close the session
        try:
            await session_gen.aclose()
        except:
            pass  # Session already closed

def create_mcp_server():
    """Create and configure the MCP server with all tools."""
    server = MCPServer()

    # Define the add_task tool
    add_task_tool = Tool(
        name="add_task",
        description="Add a new task to the user's todo list",
        input_schema=InputSchema(
            properties={
                "user_id": {
                    "type": "string",
                    "description": "UUID of the user"
                },
                "title": {
                    "type": "string",
                    "description": "Title of the task"
                },
                "description": {
                    "type": "string",
                    "description": "Optional description of the task"
                }
            },
            required=["user_id", "title"]
        ),
        output_schema=OutputSchema(
            properties={
                "success": {"type": "boolean"},
                "task_id": {"type": "string", "description": "ID of the created task"},
                "message": {"type": "string", "description": "Result message"}
            }
        ),
        handler=add_task_tool_handler
    )

    # Define the list_tasks tool
    list_tasks_tool = Tool(
        name="list_tasks",
        description="List all tasks for the user",
        input_schema=InputSchema(
            properties={
                "user_id": {
                    "type": "string",
                    "description": "UUID of the user"
                }
            },
            required=["user_id"]
        ),
        output_schema=OutputSchema(
            properties={
                "success": {"type": "boolean"},
                "tasks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "title": {"type": "string"},
                            "description": {"type": "string"},
                            "completed": {"type": "boolean"},
                            "created_at": {"type": "string"}
                        }
                    }
                }
            }
        ),
        handler=list_tasks_tool_handler
    )

    # Define the update_task tool
    update_task_tool = Tool(
        name="update_task",
        description="Update an existing task for the user",
        input_schema=InputSchema(
            properties={
                "user_id": {
                    "type": "string",
                    "description": "UUID of the user"
                },
                "task_id": {
                    "type": "string",
                    "description": "UUID of the task to update"
                },
                "title": {
                    "type": "string",
                    "description": "New title for the task (optional)"
                },
                "description": {
                    "type": "string",
                    "description": "New description for the task (optional)"
                },
                "completed": {
                    "type": "boolean",
                    "description": "New completion status for the task (optional)"
                }
            },
            required=["user_id", "task_id"]
        ),
        output_schema=OutputSchema(
            properties={
                "success": {"type": "boolean"},
                "task_id": {"type": "string", "description": "ID of the updated task"},
                "message": {"type": "string", "description": "Result message"}
            }
        ),
        handler=update_task_tool_handler
    )

    # Define the complete_task tool
    complete_task_tool = Tool(
        name="complete_task",
        description="Mark a task as completed",
        input_schema=InputSchema(
            properties={
                "user_id": {
                    "type": "string",
                    "description": "UUID of the user"
                },
                "task_id": {
                    "type": "string",
                    "description": "UUID of the task to mark as completed"
                }
            },
            required=["user_id", "task_id"]
        ),
        output_schema=OutputSchema(
            properties={
                "success": {"type": "boolean"},
                "task_id": {"type": "string", "description": "ID of the completed task"},
                "message": {"type": "string", "description": "Result message"}
            }
        ),
        handler=complete_task_tool_handler
    )

    # Define the delete_task tool
    delete_task_tool = Tool(
        name="delete_task",
        description="Delete a task from the user's list",
        input_schema=InputSchema(
            properties={
                "user_id": {
                    "type": "string",
                    "description": "UUID of the user"
                },
                "task_id": {
                    "type": "string",
                    "description": "UUID of the task to delete"
                }
            },
            required=["user_id", "task_id"]
        ),
        output_schema=OutputSchema(
            properties={
                "success": {"type": "boolean"},
                "message": {"type": "string", "description": "Result message"}
            }
        ),
        handler=delete_task_tool_handler
    )

    # Register all tools with the server
    server.register_tool(add_task_tool)
    server.register_tool(list_tasks_tool)
    server.register_tool(update_task_tool)
    server.register_tool(complete_task_tool)
    server.register_tool(delete_task_tool)

    return server

# Create the global server instance
mcp_server = create_mcp_server()