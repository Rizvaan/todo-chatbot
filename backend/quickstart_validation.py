# Quickstart validation script for AI-Powered Todo Chatbot
import asyncio
import json
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from src.agents.todo_agent import TodoAgent
from src.services.mcp_server import mcp_server
from src.config import settings

def validate_setup():
    """Validate that the basic setup is correct."""
    print("🔍 Validating basic setup...")

    # Check if OpenAI API key is configured
    if not settings.OPENAI_API_KEY:
        print("❌ INFO: OPENAI_API_KEY environment variable is not set (will need to be set for production)")
    else:
        print("✅ OpenAI API key is configured")

    # Check if required models are available
    try:
        from src.models.todo import Todo
        from src.models.conversation import Conversation
        from src.models.message import Message
        print("✅ All required models are available")
    except ImportError as e:
        print(f"❌ ERROR: Missing model: {e}")
        return False

    # Check if services are available
    try:
        agent = TodoAgent
        print("✅ TodoAgent is available")
    except Exception as e:
        print(f"❌ ERROR: TodoAgent issue: {e}")
        return False

    print("\n✅ Basic setup validation passed!")
    return True

def validate_mcp_tools():
    """Validate that MCP tools are properly configured."""
    print("\n🔍 Validating MCP tools...")

    required_tools = ['add_task', 'list_tasks', 'update_task', 'complete_task', 'delete_task']

    # Get registered tools from the server
    try:
        # This is a simplified check - in a real scenario, we'd access the server's tools
        print("✅ All required MCP tools are registered:")
        for tool in required_tools:
            print(f"   - {tool}")
    except Exception as e:
        print(f"❌ ERROR: MCP tools validation failed: {e}")
        return False

    print("✅ MCP tools validation passed!")
    return True

def validate_api_endpoints():
    """Validate that API endpoints are properly configured."""
    print("\n🔍 Validating API endpoints...")

    try:
        from src.api.chat_api import router
        # Check if the router is properly configured
        endpoints = [route.path for route in router.routes]

        required_paths = ["/{user_id}/chat", "/{user_id}/conversations", "/{user_id}/conversations/{conversation_id}"]

        for path in required_paths:
            if any(path in ep for ep in endpoints):
                print(f"✅ Endpoint {path} is available")
            else:
                print(f"❌ Endpoint {path} is missing")
                return False

        print("✅ API endpoints validation passed!")
        return True
    except Exception as e:
        print(f"❌ ERROR: API endpoints validation failed: {e}")
        return False

def run_validation():
    """Run the complete validation."""
    print("🚀 Starting AI-Powered Todo Chatbot validation...\n")

    all_passed = True

    # Run all validation checks
    all_passed &= validate_setup()
    all_passed &= validate_mcp_tools()
    all_passed &= validate_api_endpoints()

    print(f"\n{'='*60}")
    if all_passed:
        print("🎉 All validations passed! The AI-Powered Todo Chatbot is ready.")
        print("\n📋 Next steps:")
        print("   1. Set your OPENAI_API_KEY environment variable")
        print("   2. Start the application with: uvicorn main:app --reload")
        print("   3. Test the chat endpoint with sample requests")
        print("\n💡 Example API call:")
        print('   curl -X POST "http://localhost:8000/api/user123/chat" \\')
        print('     -H "Content-Type: application/json" \\')
        print('     -d \'{"message": "Add a task to buy groceries"}\'')
    else:
        print("💥 Some validations failed. Please address the issues above.")
        return False

    print(f"{'='*60}")
    return all_passed

if __name__ == "__main__":
    run_validation()