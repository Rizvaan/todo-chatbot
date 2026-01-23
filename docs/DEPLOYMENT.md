# Deployment Guide

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (or Neon PostgreSQL account)
- Environment variables configured

## Environment Variables

### Backend (`.env` in backend/ directory)

```
DATABASE_URL=postgresql://username:password@host:port/database_name
SECRET_KEY=your-super-secret-jwt-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
APP_NAME=Phase II Todo API
```

### Frontend (`.env.local` in frontend/ directory)

```
NEXT_PUBLIC_API_BASE_URL=https://your-backend-domain.com/api
```

## Backend Deployment

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Run migrations or create tables manually
python -m backend.src.database.setup
```

### 3. Start the Server

```bash
cd backend
uvicorn backend.src.main:app --host 0.0.0.0 --port 8000
```

Or with gunicorn for production:

```bash
gunicorn backend.src.main:app --workers 4 --bind 0.0.0.0:8000
```

## Frontend Deployment

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Build the Application

```bash
npm run build
```

### 3. Start the Server

```bash
npm start
```

Or with Next.js:

```bash
npm run start
```

## Docker Deployment (Optional)

### Backend Dockerfile

```Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ .

EXPOSE 8000

CMD ["uvicorn", "backend.src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile

```Dockerfile
FROM node:18-alpine

WORKDIR /app

COPY frontend/package*.json ./
RUN npm install

COPY frontend/ .

EXPOSE 3000

RUN npm run build

CMD ["npm", "start"]
```

## Health Checks

The application provides a health check endpoint:

`GET /health` - Returns `{"status": "healthy"}` when operational

## Monitoring

- API request logging is enabled by default
- Error logs are written to standard output
- Use your preferred log aggregation tool for production monitoring