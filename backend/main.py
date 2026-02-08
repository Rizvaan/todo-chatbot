import sys
import os
# Add the backend directory to the path so modules can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import routers with relative paths
from src.api import auth_router, todo_router, chat_api
from src.middleware.error_handler import add_logging_middleware, handle_exception
from src.config import settings

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

# Add logging middleware
add_logging_middleware(app)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return await handle_exception(request, exc)

# CORS middleware - allow all for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router.router, prefix="/api/auth", tags=["auth"])
app.include_router(todo_router.router, prefix="/api/todos", tags=["todos"])
app.include_router(chat_api.router, prefix="/api", tags=["chat"])

@app.get("/")
def read_root():
    return {"message": "Phase II Todo API is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)