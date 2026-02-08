# AI-Powered Todo Chatbot API Documentation

## Overview

The AI-Powered Todo Chatbot provides a conversational interface for managing todos using natural language. The system leverages OpenAI's API and MCP (Model Context Protocol) tools to interpret user commands and perform todo operations.

## API Endpoints

### Chat Endpoint
`POST /api/{user_id}/chat`

Process a user message in the todo management chat.

#### Parameters
- `user_id` (path): Unique identifier for the user

#### Request Body
```json
{
  "conversation_id": "optional-conversation-uuid",
  "message": "required user message"
}
```

#### Response
```json
{
  "conversation_id": "conversation-uuid",
  "response": "assistant response",
  "tool_calls": [
    {
      "tool_name": "tool_name",
      "arguments": {},
      "result": "execution_result"
    }
  ]
}
```

#### Examples
```
curl -X POST "/api/user123/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task to buy groceries tomorrow"}'

curl -X POST "/api/user123/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me my tasks"}'
```

### Get User Conversations
`GET /api/{user_id}/conversations`

Retrieve all conversations for a specific user.

#### Response
```json
[
  {
    "id": "conversation-id",
    "title": "conversation title",
    "created_at": "timestamp",
    "updated_at": "timestamp",
    "message_count": 5
  }
]
```

### Get Conversation Messages
`GET /api/{user_id}/conversations/{conversation_id}`

Retrieve all messages for a specific conversation.

#### Response
```json
{
  "id": "conversation-id",
  "title": "conversation title",
  "created_at": "timestamp",
  "updated_at": "timestamp",
  "messages": [
    {
      "id": "message-id",
      "role": "user|assistant|system",
      "content": "message content",
      "created_at": "timestamp",
      "tool_calls": {}
    }
  ]
}
```

## Available Tools

The system exposes the following MCP tools that the AI agent can use:

### add_task
Add a new task to the user's todo list.

Parameters:
- `user_id`: UUID of the user
- `title`: Title of the task (required)
- `description`: Optional description of the task

### list_tasks
List all tasks for the user.

Parameters:
- `user_id`: UUID of the user

### update_task
Update an existing task for the user.

Parameters:
- `user_id`: UUID of the user
- `task_id`: UUID of the task to update
- `title`: New title for the task (optional)
- `description`: New description for the task (optional)
- `completed`: New completion status for the task (optional)

### complete_task
Mark a task as completed.

Parameters:
- `user_id`: UUID of the user
- `task_id`: UUID of the task to mark as completed

### delete_task
Delete a task from the user's list.

Parameters:
- `user_id`: UUID of the user
- `task_id`: UUID of the task to delete

## Environment Variables

Required environment variables for the application:

- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL`: OpenAI model to use (default: gpt-4-turbo-preview)
- `DATABASE_URL`: Database connection string
- `SECRET_KEY`: Secret key for JWT tokens
- `MCP_SERVER_HOST`: MCP server host (default: localhost)
- `MCP_SERVER_PORT`: MCP server port (default: 8001)

## Authentication

The system verifies that the user exists in the database before allowing operations. The `user_id` parameter is validated as a UUID and checked against the users table.

## Error Handling

The API returns appropriate HTTP status codes:
- `200`: Success
- `400`: Bad request (invalid input)
- `401`: Unauthorized (invalid user_id)
- `404`: Not found (conversation not found)
- `500`: Internal server error

## Running the Application

1. Set up the required environment variables
2. Install dependencies: `pip install -r requirements.txt`
3. Start the application: `uvicorn main:app --reload`