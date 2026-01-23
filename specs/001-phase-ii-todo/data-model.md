# Data Model: Phase II Todo Application

## User Entity

**Fields**:
- id: UUID (Primary Key, auto-generated)
- email: String (Unique, required, validated as email format)
- password_hash: String (Required, stored as hashed value)
- created_at: DateTime (Auto-generated timestamp)
- updated_at: DateTime (Auto-generated timestamp, updated on changes)

**Validation Rules**:
- Email must be a valid email format
- Password must meet security requirements (minimum length, etc.)
- Email must be unique across all users

**Relationships**:
- One-to-many relationship with Todo entity (one user can have many todos)

## Todo Entity

**Fields**:
- id: UUID (Primary Key, auto-generated)
- title: String (Required, max length 255)
- description: String (Optional, max length 1000)
- completed: Boolean (Default: false)
- user_id: UUID (Foreign Key to User.id, required)
- created_at: DateTime (Auto-generated timestamp)
- updated_at: DateTime (Auto-generated timestamp, updated on changes)

**Validation Rules**:
- Title is required and must not be empty
- Title must be between 1-255 characters
- Description, if provided, must be between 1-1000 characters
- user_id must reference an existing user

**State Transitions**:
- completed: false → true (when marking as complete)
- completed: true → false (when marking as incomplete)

**Relationships**:
- Many-to-one relationship with User entity (many todos belong to one user)

## Database Schema Relationships

```
User (1) <---> (Many) Todo
User.id ←→ Todo.user_id (Foreign Key)
```

## Access Control Rules

- Users can only access/modify their own todos
- Users cannot access other users' todos
- Admin functionality is not implemented (as per requirements)