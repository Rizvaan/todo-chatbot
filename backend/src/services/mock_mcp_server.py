"""
Mock MCP Server for development purposes
This is a temporary solution to allow the backend to start without the full MCP server
"""
import asyncio
from typing import Any, Dict, Callable
from python_mcp.types import Tool, InputSchema, OutputSchema  # type: ignore

class MockMCPServer:
    """Mock MCP Server that simulates the real server but doesn't actually start it"""

    def __init__(self):
        self.tools = []
        print("⚠️  Mock MCP Server initialized - Tools will be registered but not started")

    def register_tool(self, tool: Tool):
        """Register a tool with the server"""
        self.tools.append(tool)
        print(f"📦 Registered tool: {tool.name}")

    def get_tools(self):
        """Get all registered tools"""
        return self.tools

# Try to import the real server, fall back to mock if it fails
try:
    from python_mcp.server import MCPServer
    print("✅ Real MCP Server imported successfully")
except ImportError as e:
    print(f"⚠️  Could not import real MCP Server: {e}")
    print("⚠️  Using mock server for development")

    # Create a mock MCPServer class that mimics the real one
    class MCPServer:
        def __init__(self):
            self.tools = []

        def register_tool(self, tool):
            self.tools.append(tool)

    # Mock the types as well
    class Tool:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

    class InputSchema:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

    class OutputSchema:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

# Export the server instance
mcp_server = MockMCPServer() if 'MCPServer' not in globals() else MCPServer()