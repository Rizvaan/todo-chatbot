#!/usr/bin/env python3
"""
Debug script to test the AI chatbot task creation functionality
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from main import app
from src.models.user import User
from src.database.session import get_session_sync
from werkzeug.security import generate_password_hash
import uuid

def debug_chatbot_functionality():
    """Debug the chatbot task creation functionality"""
    client = TestClient(app)

    print("🔍 Debugging AI Chatbot Task Creation...")

    # Create a test user if not exists
    with get_session_sync() as session:
        # Check if test user already exists
        test_user = session.query(User).filter(User.email == "debug@example.com").first()

        if not test_user:
            # Create a new test user
            user = User(
                email="debug@example.com",
                password_hash=generate_password_hash("password123"),
                first_name="Debug",
                last_name="User"
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            user_id = str(user.id)
            print(f"✅ Created debug user with ID: {user_id}")
        else:
            user_id = str(test_user.id)
            print(f"✅ Found existing debug user with ID: {user_id}")

    # Test 1: Send a message to the AI requesting to add a task
    print(f"\n💬 Testing AI task creation for user: {user_id[:8]}...")

    response = client.post(
        f"/api/{user_id}/chat",
        json={
            "message": "Add a task: Buy groceries from AI",
            "conversation_id": None
        }
    )

    print(f"Response status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"✅ Chat API successful!")
        print(f"Conversation ID: {data['conversation_id']}")
        print(f"AI Response: {data['response'][:100]}...")
        print(f"Tool calls made: {len(data['tool_calls'])}")

        # Check if add_task tool was called
        add_task_called = False
        for tool_call in data['tool_calls']:
            print(f"  Tool: {tool_call['tool_name']} - Success: {tool_call['result'].get('success', False)}")
            if tool_call['tool_name'] == 'add_task':
                add_task_called = True
                if tool_call['result'].get('success'):
                    print(f"  ✅ Task added successfully: {tool_call['result'].get('message')}")
                    print(f"  📝 Task ID: {tool_call['result'].get('task_id')}")
                else:
                    print(f"  ❌ Task addition failed: {tool_call['result'].get('error')}")

        if not add_task_called:
            print("  ⚠️  No add_task tool was called - AI may not have recognized the command")

        # Test 2: Get the user's todos to verify the task was added
        print(f"\n📋 Checking user's todos...")
        todos_response = client.get(f"/api/todos/", headers={"Authorization": "Bearer test-token"})
        if todos_response.status_code == 200:
            todos = todos_response.json()
            ai_tasks = [todo for todo in todos if "Buy groceries from AI" in todo.get('title', '')]
            print(f"Total todos: {len(todos)}")
            print(f"AI-created tasks found: {len(ai_tasks)}")
            for task in ai_tasks:
                print(f"  - {task['title']} (ID: {task['id'][:8]}...)")
        else:
            print(f"Could not fetch todos: {todos_response.status_code}")

        return True
    else:
        print(f"❌ Chat API failed: {response.status_code}, {response.text}")
        return False

if __name__ == "__main__":
    success = debug_chatbot_functionality()
    if success:
        print("\n✅ Debug completed successfully!")
    else:
        print("\n❌ Debug revealed issues!")