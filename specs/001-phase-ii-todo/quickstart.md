# Quickstart Guide: Phase II Todo Application

## Project Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL (or access to Neon Serverless PostgreSQL)
- Git

### Backend Setup
1. Install Python dependencies: `pip install fastapi uvicorn sqlmodel python-multipart better-auth psycopg2-binary`
2. Set up environment variables:
   - `DATABASE_URL`: Connection string for Neon PostgreSQL
   - `SECRET_KEY`: Secret key for JWT tokens
3. Run database migrations: `python manage.py migrate`
4. Start the backend: `uvicorn main:app --reload`

### Frontend Setup
1. Install Node dependencies: `npm install`
2. Set environment variables in `.env.local`:
   - `NEXT_PUBLIC_API_URL`: Base URL for the backend API
3. Start the development server: `npm run dev`

## Running the Application

### Development
- Backend: `uvicorn main:app --reload`
- Frontend: `npm run dev`
- Access the application at `http://localhost:3000`

### Environment Variables
- `DATABASE_URL`: Database connection string
- `SECRET_KEY`: JWT secret key
- `NEXT_PUBLIC_API_URL`: Backend API URL
- `BETTER_AUTH_SECRET`: Better Auth secret
- `BETTER_AUTH_URL`: Better Auth URL

## Key Endpoints

### Authentication
- POST `/api/auth/signup` - Create a new account
- POST `/api/auth/signin` - Sign in to existing account

### Todo Operations
- GET `/api/todos` - Get all user's todos
- POST `/api/todos` - Create a new todo
- GET `/api/todos/{id}` - Get specific todo
- PUT `/api/todos/{id}` - Update a todo
- DELETE `/api/todos/{id}` - Delete a todo
- PATCH `/api/todos/{id}/toggle-complete` - Toggle completion status

## Database Schema
The application uses two main tables:
- `users`: Stores user accounts (email, password hash, timestamps)
- `todos`: Stores todo items (title, description, completion status, user association)