# Quickstart Guide: AI-Powered Todo Chatbot

## Setup

1. **Environment**: Ensure Python 3.11+ is installed
2. **Dependencies**: Install required packages:
   ```bash
   pip install fastapi openai python-mcp sqlmodel psycopg2-binary
   ```
3. **Database**: Ensure Neon PostgreSQL connection is configured
4. **Authentication**: Verify Better Auth integration from Phase II is available

## Architecture Overview

The system consists of three main components:

1. **Chat API Layer**: FastAPI endpoint that receives user messages and coordinates the interaction
2. **AI Agent Layer**: OpenAI Agent that processes natural language and decides which tools to use
3. **MCP Tool Layer**: MCP server exposing database operations as callable tools

## API Endpoint

**Endpoint**: `POST /api/{user_id}/chat`

**Request Body**:
```json
{
  "conversation_id": "optional-conversation-uuid",
  "message": "required user message"
}
```

**Response**:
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

## MCP Tools Available

1. `add_task`: Create a new todo
2. `list_tasks`: Retrieve existing todos
3. `update_task`: Modify an existing todo
4. `complete_task`: Mark a todo as completed
5. `delete_task`: Remove a todo

## Development Workflow

1. Start the MCP server
2. Initialize the OpenAI agent with available tools
3. Call the chat endpoint with user messages
4. Observe the agent's tool selection and execution
5. Verify database changes occurred correctly

## Testing

Run the following to verify the system works:
```bash
# Test creating a task
curl -X POST "/api/user123/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task to buy groceries"}'

# Test listing tasks
curl -X POST "/api/user123/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "What tasks do I have?"}'
```