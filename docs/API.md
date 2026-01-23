# API Documentation

## Base URL

`http://localhost:8000/api` (development) or your deployed URL

## Authentication

Most endpoints require authentication. Include the JWT token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## Endpoints

### Authentication

#### POST `/auth/register`

Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123"
}
```

**Response:**
```json
{
  "id": "uuid-string",
  "email": "user@example.com"
}
```

**Errors:**
- 400: Invalid email format, weak password, or email already registered

#### POST `/auth/login`

Authenticate and get access token.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123"
}
```

**Response:**
```json
{
  "access_token": "jwt-token-string",
  "token_type": "bearer",
  "user_id": "uuid-string",
  "email": "user@example.com"
}
```

**Errors:**
- 401: Incorrect email or password

### Todo Management

#### GET `/todos/`

Get all todos for the authenticated user.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": "uuid-string",
    "title": "Todo title",
    "description": "Todo description",
    "completed": false,
    "created_at": "2023-01-01T00:00:00",
    "updated_at": "2023-01-01T00:00:00",
    "user_id": "user-uuid-string"
  }
]
```

#### POST `/todos/`

Create a new todo.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "title": "New Todo",
  "description": "Description of the new todo"
}
```

**Response:**
```json
{
  "id": "uuid-string",
  "title": "New Todo",
  "description": "Description of the new todo",
  "completed": false,
  "created_at": "2023-01-01T00:00:00",
  "updated_at": "2023-01-01T00:00:00",
  "user_id": "user-uuid-string"
}
```

#### GET `/todos/{todo_id}`

Get a specific todo.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
Same as POST `/todos/` response

**Errors:**
- 404: Todo not found or not owned by user

#### PUT `/todos/{todo_id}`

Update a specific todo.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "title": "Updated title",
  "description": "Updated description",
  "completed": true
}
```

**Response:**
Same as POST `/todos/` response

**Errors:**
- 404: Todo not found or not owned by user

#### DELETE `/todos/{todo_id}`

Delete a specific todo.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "message": "Todo deleted successfully"
}
```

**Errors:**
- 404: Todo not found or not owned by user