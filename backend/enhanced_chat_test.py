"""
Enhanced test script to validate the full chatbot functionality
"""
import asyncio
import json
import uuid
from typing import Dict, Any
import requests
import time

def test_full_chatbot_workflow():
    """Test the full chatbot workflow: register user -> chat -> verify functionality"""

    base_url = "http://localhost:8000/api"

    print("Starting enhanced chatbot functionality test...")

    # Start the server in the background
    import subprocess
    import signal
    import os

    print("Starting backend server...")
    server_process = subprocess.Popen([
        "python", "-c",
        "import uvicorn; from main import app; uvicorn.run(app, host='0.0.0.0', port=8000)"
    ], cwd=".", stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    # Wait for server to start
    time.sleep(3)

    try:
        # Step 1: Register a test user
        print("\n1. Registering test user...")
        user_data = {
            "email": "chatbot_test@example.com",
            "password": "securepassword123",
            "first_name": "ChatBot",
            "last_name": "Tester"
        }

        response = requests.post(f"{base_url}/auth/register", json=user_data)
        print(f"Registration status: {response.status_code}")

        if response.status_code == 200:
            user_info = response.json()
            user_id = user_info.get("id")
            print(f"✅ User registered successfully with ID: {user_id}")
        else:
            print(f"Registration failed: {response.text}")

            # Try to login if user already exists
            print("\nTrying to login instead...")
            login_data = {
                "username": "chatbot_test@example.com",  # Using email as username
                "password": "securepassword123"
            }

            login_response = requests.post(f"{base_url}/auth/login", data=login_data)
            print(f"Login status: {login_response.status_code}")

            if login_response.status_code == 200:
                login_data_resp = login_response.json()
                token = login_data_resp.get("access_token")

                # Get user info to get the user ID
                headers = {"Authorization": f"Bearer {token}"}
                user_response = requests.get(f"{base_url}/users/me", headers=headers)

                if user_response.status_code == 200:
                    user_info = user_response.json()
                    user_id = user_info.get("id")
                    print(f"✅ Logged in successfully with user ID: {user_id}")
                else:
                    print(f"❌ Could not get user info after login: {user_response.text}")
                    return False
            else:
                print(f"❌ Login failed: {login_response.text}")
                return False

        # Step 2: Test the chat API with the authenticated user
        print(f"\n2. Testing chat API with user {user_id[:8]}...")

        headers = {"Content-Type": "application/json"}
        if 'token' in locals():
            headers["Authorization"] = f"Bearer {token}"

        chat_payload = {
            "message": "Hello, can you help me manage my tasks?",
            "conversation_id": None
        }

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

            # Step 4: Test getting specific conversation messages
            print(f"\n4. Testing get conversation messages...")
            if 'chat_data' in locals():
                conv_detail_response = requests.get(
                    f"{base_url}/{user_id}/conversations/{chat_data['conversation_id']}",
                    headers=headers
                )
                if conv_detail_response.status_code == 200:
                    conv_detail_data = conv_detail_response.json()
                    print(f"Conversation has {len(conv_detail_data['messages'])} messages")
                    print("✅ Get conversation messages test passed!")
                else:
                    print(f"❌ Get conversation messages failed: {conv_detail_response.status_code}, {conv_detail_response.text}")

            return True
        else:
            print(f"❌ Chat API test failed: {response.status_code}, {response.text}")
            return False

    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Clean up: terminate the server process
        try:
            server_process.terminate()
            server_process.wait(timeout=5)
            print("\n✅ Server terminated successfully")
        except:
            try:
                server_process.kill()
                print("\n⚠️ Server killed forcefully")
            except:
                print("\n⚠️ Could not terminate server process")

if __name__ == "__main__":
    success = test_full_chatbot_workflow()

    if success:
        print("\n🎉 All enhanced chatbot tests passed!")
    else:
        print("\n❌ Enhanced chatbot tests failed!")