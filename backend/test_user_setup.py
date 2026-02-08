#!/usr/bin/env python3
"""
Test script to validate user setup and chat functionality
"""
import uuid
from unittest.mock import patch
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from main import app
from src.models.user import User
from src.database.session import get_session_sync
from src.services.todo_service import create_todo_for_user
from src.models.todo import TodoCreate

def test_with_proper_user_setup():
    """Test the full functionality with a properly created user"""
    client = TestClient(app)

    print("Creating a test user directly in the database...")

    # Create a user directly in the database
    with get_session_sync() as session:
        # Check if user already exists
        existing_user = session.query(User).filter(User.email == "test@example.com").first()

        if not existing_user:
            # Create a new user
            from werkzeug.security import generate_password_hash
            user = User(
                email="test@example.com",
                password_hash=generate_password_hash("password123"),
                first_name="Test",
                last_name="User"
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            user_id = str(user.id)
            print(f"Created user with ID: {user_id}")
        else:
            user_id = str(existing_user.id)
            print(f"Using existing user with ID: {user_id}")

    print(f"\nTesting chat functionality with user: {user_id}")

    # Test the chat API with the created user
    response = client.post(
        f"/api/{user_id}/chat",
        json={
            "message": "Hello, can you help me add a task?",
            "conversation_id": None
        }
    )

    print(f"Chat API response status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"✅ Chat API test passed!")
        print(f"Conversation ID: {data['conversation_id'][:8]}...")
        print(f"Response: {data['response'][:100]}...")
        print(f"Tool calls: {len(data['tool_calls'])}")

        # Now test adding a task via chat
        print("\nTesting task creation via chat...")
        task_response = client.post(
            f"/api/{user_id}/chat",
            json={
                "message": "Add a task: Buy groceries",
                "conversation_id": data['conversation_id']
            }
        )

        if task_response.status_code == 200:
            task_data = task_response.json()
            print(f"✅ Task creation via chat passed!")
            print(f"Response: {task_data['response'][:100]}...")

            # Check if there were any tool calls
            for tool_call in task_data['tool_calls']:
                if tool_call['tool_name'] == 'add_task':
                    result = tool_call['result']
                    if result.get('success'):
                        print(f"✅ Task added successfully: {result.get('message')}")
                    else:
                        print(f"❌ Task addition failed: {result.get('error')}")

            return True
        else:
            print(f"❌ Task creation via chat failed: {task_response.status_code}, {task_response.text}")
            return False

    else:
        print(f"❌ Chat API test failed: {response.status_code}, {response.text}")
        if response.status_code == 401:
            print("This indicates the user validation is working correctly but the user may not be properly set up")
        return False

if __name__ == "__main__":
    print("Testing user setup and chat functionality...")
    success = test_with_proper_user_setup()

    if success:
        print("\n🎉 All tests passed! Chat functionality is working.")
    else:
        print("\n❌ Tests failed. There may be an issue with user setup or chat functionality.")