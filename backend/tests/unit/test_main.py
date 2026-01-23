import pytest
from fastapi.testclient import TestClient
from backend.src.main import app


def test_read_root():
    """Test the root endpoint."""
    client = TestClient(app)

    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Phase II Todo API is running!"}


def test_health_check():
    """Test the health check endpoint."""
    client = TestClient(app)

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}