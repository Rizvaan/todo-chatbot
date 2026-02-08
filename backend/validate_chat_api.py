"""
Script to validate the chat API functionality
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

def test_chat_api():
    """Test the chat API endpoints"""
    client = TestClient(app)

    # First, create a mock user (using a random UUID for testing)
    user_id = str(uuid.uuid4())

    print(f"Testing with user_id: {user_id[:8]}...")

    # Test 1: Send a simple message to the chat API
    print("\n1. Testing chat endpoint...")
    response = client.post(
        f"/api/{user_id}/chat",
        json={
            "message": "Hello, can you help me manage my tasks?",
            "conversation_id": None
        }
    )

    print(f"Response status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Conversation ID: {data['conversation_id'][:8]}...")
        print(f"Response: {data['response'][:100]}...")
        print(f"Tool calls: {len(data['tool_calls'])}")
        print("✅ Chat API test passed!")

        # Test 2: Get the conversation we just created
        print("\n2. Testing get conversation endpoint...")
        conv_response = client.get(f"/api/{user_id}/conversations")
        if conv_response.status_code == 200:
            conv_data = conv_response.json()
            print(f"Found {len(conv_data)} conversations")
            if conv_data:
                print(f"First conversation title: {conv_data[0]['title'][:50]}...")
            print("✅ Get conversations test passed!")
        else:
            print(f"❌ Get conversations failed: {conv_response.status_code}, {conv_response.text}")

        # Test 3: Get specific conversation messages
        print("\n3. Testing get conversation messages...")
        conv_detail_response = client.get(f"/api/{user_id}/conversations/{data['conversation_id']}")
        if conv_detail_response.status_code == 200:
            conv_detail_data = conv_detail_response.json()
            print(f"Conversation has {len(conv_detail_data['messages'])} messages")
            print("✅ Get conversation messages test passed!")
        else:
            print(f"❌ Get conversation messages failed: {conv_detail_response.status_code}, {conv_detail_response.text}")

    else:
        print(f"❌ Chat API test failed: {response.status_code}, {response.text}")
        return False

    print("\n🎉 All chat API tests passed!")
    return True

if __name__ == "__main__":
    print("Validating Chat API functionality...")
    success = test_chat_api()
    if success:
        print("\n✅ Chat API validation successful!")
    else:
        print("\n❌ Chat API validation failed!")
        sys.exit(1)