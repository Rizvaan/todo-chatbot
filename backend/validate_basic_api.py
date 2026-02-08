"""
Script to validate the chat API functionality without MCP server
"""
import asyncio
import json
import uuid
from typing import Dict, Any

# Add the backend directory to the path so modules can be imported
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from main import app

def test_basic_endpoints():
    """Test basic API endpoints without chat functionality"""
    client = TestClient(app)

    print("Testing basic endpoints...")

    # Test root endpoint
    print("\n1. Testing root endpoint...")
    response = client.get("/")
    print(f"Root endpoint status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response: {data}")
        print("✅ Root endpoint test passed!")
    else:
        print(f"❌ Root endpoint test failed: {response.status_code}, {response.text}")
        return False

    # Test health endpoint
    print("\n2. Testing health endpoint...")
    response = client.get("/health")
    print(f"Health endpoint status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Response: {data}")
        print("✅ Health endpoint test passed!")
    else:
        print(f"❌ Health endpoint test failed: {response.status_code}, {response.text}")
        return False

    print("\n🎉 All basic endpoint tests passed!")
    return True

if __name__ == "__main__":
    print("Validating basic API functionality...")
    success = test_basic_endpoints()
    if success:
        print("\n✅ Basic API validation successful!")
    else:
        print("\n❌ Basic API validation failed!")
        sys.exit(1)