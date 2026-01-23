# Phase II Todo Application - Documentation

## Overview

The Phase II Todo Application is a full-stack web application that allows users to manage their personal todo lists with secure authentication.

## Features

- User registration and authentication
- Secure todo management (Create, Read, Update, Delete)
- User-specific data isolation
- Responsive web interface
- RESTful API backend

## Tech Stack

- **Backend**: Python with FastAPI, SQLModel, PostgreSQL
- **Frontend**: Next.js with React
- **Authentication**: JWT-based authentication
- **Database**: Neon PostgreSQL
- **Deployment**: Standard web application deployment

## Architecture

The application follows a standard client-server architecture:

```
┌─────────────┐    HTTP/JSON    ┌─────────────┐
│   Frontend  │ ◄──────────────►│   Backend   │
│  (Next.js)  │                 │  (FastAPI)  │
└─────────────┘                 └─────────────┘
                                    │
                              ┌─────────────┐
                              │   Database  │
                              │ (PostgreSQL)│
                              └─────────────┘
```

## API Endpoints

### Authentication (`/api/auth/`)

- `POST /register` - Register a new user
- `POST /login` - Authenticate and get access token

### Todos (`/api/todos/`)

- `GET /` - Get all todos for authenticated user
- `POST /` - Create a new todo
- `GET /{todo_id}` - Get a specific todo
- `PUT /{todo_id}` - Update a specific todo
- `DELETE /{todo_id}` - Delete a specific todo

## Security

- JWT-based authentication with Bearer tokens
- Password hashing using bcrypt
- User-scoped data access control
- Input validation and sanitization