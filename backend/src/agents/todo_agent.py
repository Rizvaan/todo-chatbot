import os
import uuid
from typing import List, Dict, Any
from openai import OpenAI
from ..config import settings
from ..services.mcp_server import mcp_server
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TodoAgent:
    def __init__(self):
        """Initialize the Todo Agent with OpenAI client and available tools."""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable is required")

        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

        # Get the available tools from the MCP server
        self.tools = self._get_available_tools()

        logger.info(f"TodoAgent initialized with model: {self.model} and {len(self.tools)} tools")

    def _get_available_tools(self) -> List[Dict[str, Any]]:
        """Extract tool definitions from the MCP server for use with OpenAI."""
        # For now, define the tools manually as they would be exposed by the MCP server
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Add a new task to the user's todo list",
                    "parameters": {
                        "type": "object",
                        "properties": {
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
                        "required": ["user_id", "title"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "List all tasks for the user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "UUID of the user"
                            }
                        },
                        "required": ["user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update an existing task for the user",
                    "parameters": {
                        "type": "object",
                        "properties": {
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
                        "required": ["user_id", "task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task",
                    "description": "Mark a task as completed",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "UUID of the user"
                            },
                            "task_id": {
                                "type": "string",
                                "description": "UUID of the task to mark as completed"
                            }
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Delete a task from the user's list",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "UUID of the user"
                            },
                            "task_id": {
                                "type": "string",
                                "description": "UUID of the task to delete"
                            }
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            }
        ]

        return tools

    def process_message(self, user_id: str, message: str, conversation_history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Process a user message using the OpenAI agent and available tools.

        Args:
            user_id: The ID of the user
            message: The user's message
            conversation_history: Previous conversation messages

        Returns:
            Dictionary containing the response and any tool calls made
        """
        logger.info(f"Processing message for user {user_id}: {message[:100]}...")

        # Prepare the messages for the OpenAI API
        messages = []

        # Add system message to set the context
        messages.append({
            "role": "system",
            "content": """You are an intelligent AI assistant for managing todos. Help users create, list, update, complete, and delete their tasks.
            Always use the appropriate tools for these operations. Be helpful, friendly, and concise in your responses.
            If the user asks for general information not related to tasks, politely guide them back to task management.
            When using tools, always provide clear feedback to the user about what happened."""
        })

        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)

        # Add the current user message
        messages.append({
            "role": "user",
            "content": message
        })

        try:
            # Call the OpenAI API with tools
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools,
                tool_choice="auto",  # Let the model decide when to use tools
                temperature=0.7  # Add some creativity while maintaining reliability
            )

            # Extract the response
            choice = response.choices[0]
            message_response = choice.message

            result = {
                "response": "",
                "tool_calls": [],
                "conversation_id": None  # Will be set by the API layer
            }

            # Handle the assistant's response
            if message_response.content:
                result["response"] = message_response.content

            # Handle any tool calls
            if message_response.tool_calls:
                for tool_call in message_response.tool_calls:
                    tool_name = tool_call.function.name
                    arguments_str = tool_call.function.arguments

                    logger.info(f"Tool call: {tool_name}")

                    # Parse the arguments
                    import json
                    try:
                        args_dict = json.loads(arguments_str)
                    except json.JSONDecodeError as e:
                        logger.error(f"Failed to parse tool arguments: {e}")
                        tool_result = {
                            "name": tool_name,
                            "arguments": {},
                            "result": {
                                "success": False,
                                "error": f"Failed to parse tool arguments: {str(e)}"
                            }
                        }
                        result["tool_calls"].append(tool_result)
                        continue

                    # Add user_id to the arguments if not present (for some tools)
                    if "user_id" not in args_dict:
                        args_dict["user_id"] = user_id

                    # Validate required arguments
                    if "user_id" not in args_dict:
                        tool_result = {
                            "name": tool_name,
                            "arguments": args_dict,
                            "result": {
                                "success": False,
                                "error": "Missing required user_id parameter"
                            }
                        }
                        result["tool_calls"].append(tool_result)
                        continue

                    # Execute the tool call by importing and calling the appropriate function
                    try:
                        if tool_name == "add_task":
                            from ..services.todo_service import create_todo_for_user
                            from ..models.todo import TodoCreate
                            from ..database.session import get_session_sync

                            # Validate required arguments
                            if "title" not in args_dict:
                                tool_result = {
                                    "name": tool_name,
                                    "arguments": args_dict,
                                    "result": {
                                        "success": False,
                                        "error": "Missing required 'title' parameter for add_task"
                                    }
                                }
                                result["tool_calls"].append(tool_result)
                                continue

                            # Get a database session
                            with get_session_sync() as session:
                                todo_create = TodoCreate(
                                    title=args_dict.get("title"),
                                    description=args_dict.get("description", ""),
                                    completed=False
                                )
                                created_todo = create_todo_for_user(session, todo_create, uuid.UUID(args_dict["user_id"]))

                                tool_result = {
                                    "name": tool_name,
                                    "arguments": args_dict,
                                    "result": {
                                        "success": True,
                                        "task_id": str(created_todo.id),
                                        "message": f"Task '{created_todo.title}' added successfully"
                                    }
                                }

                        elif tool_name == "list_tasks":
                            from ..services.todo_service import get_todos_by_user
                            from ..database.session import get_session_sync

                            # Get a database session
                            with get_session_sync() as session:
                                todos = get_todos_by_user(session, uuid.UUID(args_dict["user_id"]))

                                tool_result = {
                                    "name": tool_name,
                                    "arguments": args_dict,
                                    "result": {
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
                                }

                        elif tool_name == "update_task":
                            from ..services.todo_service import update_todo_for_user
                            from ..models.todo import TodoUpdate
                            from ..database.session import get_session_sync

                            # Validate required arguments
                            if "task_id" not in args_dict:
                                tool_result = {
                                    "name": tool_name,
                                    "arguments": args_dict,
                                    "result": {
                                        "success": False,
                                        "error": "Missing required 'task_id' parameter for update_task"
                                    }
                                }
                                result["tool_calls"].append(tool_result)
                                continue

                            # Get a database session
                            with get_session_sync() as session:
                                update_data = {}
                                if "title" in args_dict and args_dict["title"] is not None:
                                    update_data["title"] = args_dict["title"]
                                if "description" in args_dict and args_dict["description"] is not None:
                                    update_data["description"] = args_dict["description"]
                                if "completed" in args_dict and args_dict["completed"] is not None:
                                    update_data["completed"] = args_dict["completed"]

                                if not update_data:
                                    tool_result = {
                                        "name": tool_name,
                                        "arguments": args_dict,
                                        "result": {
                                            "success": False,
                                            "error": "No update parameters provided"
                                        }
                                    }
                                    result["tool_calls"].append(tool_result)
                                    continue

                                todo_update = TodoUpdate(**update_data)
                                updated_todo = update_todo_for_user(
                                    session,
                                    uuid.UUID(args_dict["task_id"]),
                                    todo_update,
                                    uuid.UUID(args_dict["user_id"])
                                )

                                if updated_todo:
                                    tool_result = {
                                        "name": tool_name,
                                        "arguments": args_dict,
                                        "result": {
                                            "success": True,
                                            "task_id": str(updated_todo.id),
                                            "message": f"Task '{updated_todo.title}' updated successfully"
                                        }
                                    }
                                else:
                                    tool_result = {
                                        "name": tool_name,
                                        "arguments": args_dict,
                                        "result": {
                                            "success": False,
                                            "error": "Task not found or user not authorized"
                                        }
                                    }

                        elif tool_name == "complete_task":
                            from ..services.todo_service import update_todo_for_user
                            from ..models.todo import TodoUpdate
                            from ..database.session import get_session_sync

                            # Validate required arguments
                            if "task_id" not in args_dict:
                                tool_result = {
                                    "name": tool_name,
                                    "arguments": args_dict,
                                    "result": {
                                        "success": False,
                                        "error": "Missing required 'task_id' parameter for complete_task"
                                    }
                                }
                                result["tool_calls"].append(tool_result)
                                continue

                            # Get a database session
                            with get_session_sync() as session:
                                todo_update = TodoUpdate(completed=True)
                                updated_todo = update_todo_for_user(
                                    session,
                                    uuid.UUID(args_dict["task_id"]),
                                    todo_update,
                                    uuid.UUID(args_dict["user_id"])
                                )

                                if updated_todo:
                                    tool_result = {
                                        "name": tool_name,
                                        "arguments": args_dict,
                                        "result": {
                                            "success": True,
                                            "task_id": str(updated_todo.id),
                                            "message": f"Task '{updated_todo.title}' marked as completed"
                                        }
                                    }
                                else:
                                    tool_result = {
                                        "name": tool_name,
                                        "arguments": args_dict,
                                        "result": {
                                            "success": False,
                                            "error": "Task not found or user not authorized"
                                        }
                                    }

                        elif tool_name == "delete_task":
                            from ..services.todo_service import delete_todo_for_user
                            from ..database.session import get_session_sync

                            # Validate required arguments
                            if "task_id" not in args_dict:
                                tool_result = {
                                    "name": tool_name,
                                    "arguments": args_dict,
                                    "result": {
                                        "success": False,
                                        "error": "Missing required 'task_id' parameter for delete_task"
                                    }
                                }
                                result["tool_calls"].append(tool_result)
                                continue

                            # Get a database session
                            with get_session_sync() as session:
                                success = delete_todo_for_user(
                                    session,
                                    uuid.UUID(args_dict["task_id"]),
                                    uuid.UUID(args_dict["user_id"])
                                )

                                if success:
                                    tool_result = {
                                        "name": tool_name,
                                        "arguments": args_dict,
                                        "result": {
                                            "success": True,
                                            "message": "Task deleted successfully"
                                        }
                                    }
                                else:
                                    tool_result = {
                                        "name": tool_name,
                                        "arguments": args_dict,
                                        "result": {
                                            "success": False,
                                            "error": "Task not found or user not authorized"
                                        }
                                    }

                        else:
                            # Unknown tool
                            tool_result = {
                                "name": tool_name,
                                "arguments": args_dict,
                                "result": {
                                    "success": False,
                                    "error": f"Unknown tool: {tool_name}"
                                }
                            }

                    except Exception as e:
                        logger.error(f"Error executing tool {tool_name}: {str(e)}")
                        import traceback
                        logger.error(traceback.format_exc())  # Log full stack trace for debugging
                        tool_result = {
                            "name": tool_name,
                            "arguments": args_dict,
                            "result": {
                                "success": False,
                                "error": f"Execution error: {str(e)}"
                            }
                        }

                    result["tool_calls"].append(tool_result)

            logger.info(f"Processed response successfully for user {user_id}")
            return result

        except Exception as e:
            logger.error(f"Error processing message for user {user_id}: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())  # Log full stack trace for debugging
            return {
                "response": "Sorry, I encountered an error processing your request. Please try again.",
                "tool_calls": [],
                "error": str(e)
            }

# Global instance of the TodoAgent
todo_agent = TodoAgent()