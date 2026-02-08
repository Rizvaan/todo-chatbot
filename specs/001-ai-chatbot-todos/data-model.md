# Data Model: AI-Powered Todo Chatbot

## Entity: Task
**Description**: Represents a user's todo item with properties for management and tracking

**Fields**:
- id: UUID (primary key)
- user_id: UUID (foreign key to user, from Phase II auth)
- title: String (required, max 255 chars)
- description: Text (optional)
- due_date: DateTime (nullable)
- completed: Boolean (default: false)
- created_at: DateTime (auto-generated)
- updated_at: DateTime (auto-generated)

**Validation rules**:
- Title must not be empty
- Due date must be in the future if provided
- User_id must reference an existing user

**State transitions**:
- Active → Completed (when marked as done)
- Completed → Active (when unmarked)

## Entity: Conversation
**Description**: Represents a conversation thread between a user and the AI assistant

**Fields**:
- id: UUID (primary key)
- user_id: UUID (foreign key to user, from Phase II auth)
- title: String (auto-generated from first message, max 100 chars)
- created_at: DateTime (auto-generated)
- updated_at: DateTime (auto-generated, updated when new messages added)

**Validation rules**:
- User_id must reference an existing user
- Title must not exceed 100 characters

## Entity: Message
**Description**: Represents individual messages within a conversation

**Fields**:
- id: UUID (primary key)
- conversation_id: UUID (foreign key to conversation)
- role: Enum (user|assistant|system)
- content: Text (required)
- tool_calls: JSON (nullable, for agent tool invocations)
- tool_call_results: JSON (nullable, for tool execution results)
- created_at: DateTime (auto-generated)

**Validation rules**:
- Conversation_id must reference an existing conversation
- Role must be one of the allowed enum values
- Content must not be empty

## Relationships:
- User (1) → (Many) Conversation (via user_id)
- Conversation (1) → (Many) Message (via conversation_id)
- User (1) → (Many) Task (via user_id)

## Extensions to Phase II Models:
- Task model extends the existing Phase II Task model with additional fields for AI interaction tracking if needed
- User model remains from Phase II authentication system
- All models maintain the same database schema and constraints as Phase II