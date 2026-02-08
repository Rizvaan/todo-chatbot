"""
Test script to properly validate the chatbot functionality
by creating a user first, then testing the chat API.
"""
import asyncio
import json
import uuid
from typing import Dict, Any
import requests

def test_full_chatbot_flow():
    """Test the full chatbot functionality from user registration to chat interaction"""

    base_url = "http://localhost:8000/api"

    print("Testing full chatbot flow...")

    # Step 1: Register a test user
    print("\n1. Registering test user...")
    user_data = {
        "email": "test_chatbot@example.com",
        "password": "testpassword123",
        "first_name": "Test",
        "last_name": "User"
    }

    try:
        response = requests.post(f"{base_url}/auth/register", json=user_data)
        print(f"Registration status: {response.status_code}")

        if response.status_code == 200:
            user_info = response.json()
            user_id = user_info.get("id") or user_info.get("user", {}).get("id")
            print(f"User registered successfully with ID: {user_id}")
        else:
            print(f"Registration failed: {response.text}")

            # Try to login if user already exists
            print("\nTrying to login instead...")
            login_data = {
                "username": "test_chatbot@example.com",
                "password": "testpassword123"
            }

            login_response = requests.post(f"{base_url}/auth/login", data=login_data)
            print(f"Login status: {login_response.status_code}")

            if login_response.status_code == 200:
                login_data = login_response.json()
                token = login_data.get("access_token")

                # Extract user ID from token or make another call to get user info
                headers = {"Authorization": f"Bearer {token}"}
                user_response = requests.get(f"{base_url}/users/me", headers=headers)

                if user_response.status_code == 200:
                    user_info = user_response.json()
                    user_id = user_info.get("id")
                    print(f"Logged in successfully with user ID: {user_id}")
                else:
                    print("Could not get user info after login")
                    return False
            else:
                print(f"Login failed: {login_response.text}")
                return False

    except Exception as e:
        print(f"Error during user registration/login: {e}")
        return False

    # Step 2: Test the chat API with the authenticated user
    print(f"\n2. Testing chat API with user {user_id[:8]}...")

    # Create headers with the token if we have one
    headers = {"Content-Type": "application/json"}
    if 'token' in locals():
        headers["Authorization"] = f"Bearer {token}"

    chat_payload = {
        "message": "Hello, can you help me manage my tasks?",
        "conversation_id": None
    }

    try:
        response = requests.post(f"{base_url}/{user_id}/chat", json=chat_payload, headers=headers)
        print(f"Chat API response status: {response.status_code}")

        if response.status_code == 200:
            chat_data = response.json()
            print(f"✅ Chat API test passed!")
            print(f"Conversation ID: {chat_data['conversation_id'][:8]}...")
            print(f"Response: {chat_data['response'][:100]}...")
            print(f"Tool calls: {len(chat_data['tool_calls'])}")

            # Step 3: Test getting conversations
            print(f"\n3. Testing get conversations for user {user_id[:8]}...")
            conv_response = requests.get(f"{base_url}/{user_id}/conversations", headers=headers)

            if conv_response.status_code == 200:
                conv_data = conv_response.json()
                print(f"Found {len(conv_data)} conversations")
                if conv_data:
                    print(f"First conversation title: {conv_data[0]['title'][:50]}...")
                print("✅ Get conversations test passed!")
            else:
                print(f"❌ Get conversations failed: {conv_response.status_code}, {conv_response.text}")

            return True
        else:
            print(f"❌ Chat API test failed: {response.status_code}, {response.text}")
            return False

    except Exception as e:
        print(f"Error during chat API test: {e}")
        return False

if __name__ == "__main__":
    print("Starting full chatbot functionality test...")
    success = test_full_chatbot_flow()

    if success:
        print("\n🎉 All chatbot tests passed!")
    else:
        print("\n❌ Chatbot tests failed!")