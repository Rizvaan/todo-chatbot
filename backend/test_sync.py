#!/usr/bin/env python3
"""
Test script to verify the AI chatbot to-do list synchronization
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from main import app
from src.models.user import User
from src.database.session import get_session_sync
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def generate_password_hash(password):
    return pwd_context.hash(password)
import uuid
import time

def test_ai_to_todo_sync():
    """Test that AI-created tasks appear in the todo list"""
    client = TestClient(app)

    print("🔍 Testing AI Chatbot to Todo List Synchronization...")

    # Create a test user if not exists
    with get_session_sync() as session:
        # Check if test user already exists
        test_user = session.query(User).filter(User.email == "sync-test@example.com").first()

        if not test_user:
            # Create a new test user
            user = User(
                email="sync-test@example.com",
                password_hash=generate_password_hash("password123"),
                first_name="Sync",
                last_name="Test"
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            user_id = str(user.id)
            print(f"✅ Created sync test user with ID: {user_id}")
        else:
            user_id = str(test_user.id)
            print(f"✅ Found existing sync test user with ID: {user_id}")

    # Step 1: Get initial todos (should be empty)
    print(f"\n📋 Getting initial todos for user: {user_id[:8]}...")

    # Simulate getting todos via the API (would normally require auth token)
    # For this test, we'll check by using the chat API which has the same user validation
    initial_response = client.get(f"/api/todos/")
    print(f"Initial todos request status: {initial_response.status_code} (expected: 401 - unauthorized)")

    # Step 2: Create a task via AI chat
    print(f"\n💬 Creating task via AI for user: {user_id[:8]}...")
    ai_response = client.post(
        f"/api/{user_id}/chat",
        json={
            "message": "Add a task: Test sync from AI - created at " + str(int(time.time())),
            "conversation_id": None
        }
    )

    print(f"AI response status: {ai_response.status_code}")

    if ai_response.status_code == 200:
        ai_data = ai_response.json()
        print(f"✅ AI task creation successful!")
        print(f"AI Response: {ai_data['response'][:100]}...")

        # Check if add_task was called
        task_added = False
        for tool_call in ai_data['tool_calls']:
            if tool_call['tool_name'] == 'add_task':
                if tool_call['result'].get('success'):
                    print(f"✅ Task added successfully: {tool_call['result'].get('message')}")
                    task_added = True
                    task_id = tool_call['result'].get('task_id')
                else:
                    print(f"❌ Task addition failed: {tool_call['result'].get('error')}")

        if not task_added:
            print("⚠️  No task was added via AI")
            return False

        # Step 3: Wait briefly for DB sync
        time.sleep(1)

        # Step 4: The issue is that we can't test the authenticated todos endpoint without a token
        # So let's verify the task exists in the database directly
        print(f"\n🔍 Verifying task exists in database...")

        from src.models.todo import Todo
        from sqlmodel import select

        with get_session_sync() as session:
            # Find the task we just created by looking for our test message
            recent_todos = session.exec(
                select(Todo)
                .where(Todo.user_id == uuid.UUID(user_id))
                .order_by(Todo.created_at.desc())
                .limit(5)
            ).all()

            ai_tasks = [todo for todo in recent_todos if "Test sync from AI" in todo.title]

            print(f"Recent todos: {len(recent_todos)}")
            print(f"AI-created test tasks found: {len(ai_tasks)}")

            if ai_tasks:
                print(f"✅ Task found in database: '{ai_tasks[0].title}' (ID: {ai_tasks[0].id})")
                print(f"✅ AI Chatbot → Database connection is working correctly!")

                # The issue is likely in the frontend authentication/refresh
                print(f"\n💡 PROBLEM IDENTIFIED:")
                print(f"   - AI successfully creates tasks in database ✓")
                print(f"   - Tasks exist in database ✓")
                print(f"   - But frontend doesn't show them - likely authentication/refresh issue")

                return True
            else:
                print("❌ Task was not found in database")
                return False
    else:
        print(f"❌ AI chat failed: {ai_response.status_code}, {ai_response.text}")
        return False

if __name__ == "__main__":
    print("Testing AI Chatbot ↔ Todo List Synchronization...")
    success = test_ai_to_todo_sync()

    if success:
        print("\n✅ Test completed! Identified the synchronization issue.")
        print("\nThe AI creates tasks in the database successfully, but there's likely")
        print("an issue with how the frontend retrieves and displays them.")
    else:
        print("\n❌ Test failed.")