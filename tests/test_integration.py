import pytest
import asyncio
import json
import sys
import os
from unittest.mock import Mock, patch, AsyncMock
from io import StringIO

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from main import app
from tools.registry import tools_registry
from tools import register_tools


class TestMCPServerIntegration:
    
    def setup_method(self):
        """Setup method called before each test."""
        # Register tools before each test
        register_tools()
    
    @pytest.mark.asyncio
    async def test_list_tools(self):
        """Test that tools can be listed successfully."""
        tools = await app.list_tools()
        
        assert len(tools) == 4  # ping, ask_gemini, analyze_file, analyze_directory
        tool_names = [tool.name for tool in tools]
        assert "ping" in tool_names
        assert "ask_gemini" in tool_names
        assert "analyze_file" in tool_names
        assert "analyze_directory" in tool_names
    
    @pytest.mark.asyncio
    async def test_call_ping_tool(self):
        """Test calling the ping tool."""
        result = await app.call_tool("ping", {"message": "test message"})
        
        assert len(result) == 1
        assert "test message" in result[0].text
    
    @pytest.mark.asyncio
    async def test_call_ask_gemini_tool(self):
        """Test calling the ask_gemini tool."""
        mock_controller = Mock()
        mock_controller.ask_gemini = AsyncMock(return_value="Mocked AI response")
        
        with patch('tools.gemini_tools.GeminiController', return_value=mock_controller):
            result = await app.call_tool("ask_gemini", {
                "query": "What is 2+2?",
                "model": "gemini-1.5-flash",
                "sandbox": False
            })
            
            assert len(result) == 1
            assert "Mocked AI response" in result[0].text
            mock_controller.ask_gemini.assert_called_once_with("What is 2+2?")
    
    @pytest.mark.asyncio
    async def test_call_nonexistent_tool(self):
        """Test calling a tool that doesn't exist."""
        with pytest.raises(Exception):  # Should raise an exception for unknown tool
            await app.call_tool("nonexistent_tool", {})
    
    @pytest.mark.asyncio
    async def test_call_tool_with_invalid_arguments(self):
        """Test calling a tool with missing required arguments."""
        result = await app.call_tool("ask_gemini", {})  # Missing required 'query' field
        
        assert len(result) == 1
        assert "Validation Error" in result[0].text
    
    def test_tools_registry_functionality(self):
        """Test that the tools registry works correctly."""
        # Test that all expected tools are registered
        registered_tools = tools_registry.list_tools()
        tool_names = [tool.name for tool in registered_tools]
        
        expected_tools = ["ping", "ask_gemini", "analyze_file", "analyze_directory"]
        for expected_tool in expected_tools:
            assert expected_tool in tool_names
    
    @pytest.mark.asyncio
    async def test_analyze_file_tool_integration(self):
        """Test analyze_file tool integration."""
        import tempfile
        
        # Create a temporary test file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.py') as temp_file:
            temp_file.write("def hello():\n    return 'Hello, World!'")
            temp_path = temp_file.name
        
        try:
            mock_controller = Mock()
            mock_controller.analyze = AsyncMock(return_value="This is a Python function that returns a greeting.")
            
            with patch('tools.gemini_tools.gemini.GeminiController', return_value=mock_controller):
                result = await app.call_tool("analyze_file", {
                    "file_path": temp_path,
                    "analysis_type": "summary",
                    "prompt": "Describe this function",
                    "sandbox": False
                })
                
                assert len(result) == 1
                assert "Python function" in result[0].text
                mock_controller.analyze.assert_called_once()
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_analyze_directory_tool_integration(self):
        """Test analyze_directory tool integration."""
        import tempfile
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            with open(os.path.join(temp_dir, "main.py"), "w") as f:
                f.write("print('Hello World')")
            with open(os.path.join(temp_dir, "README.md"), "w") as f:
                f.write("# Test Project")
            
            mock_controller = Mock()
            mock_controller.analyze = AsyncMock(return_value="This directory contains a simple Python project.")
            
            with patch('tools.gemini_tools.gemini.GeminiController', return_value=mock_controller):
                result = await app.call_tool("analyze_directory", {
                    "directory_path": temp_dir,
                    "analysis_type": "summary",
                    "prompt": "Analyze this project structure",
                    "sandbox": False
                })
                
                assert len(result) == 1
                assert "Python project" in result[0].text
                mock_controller.analyze.assert_called_once()


class TestMCPProtocolMessages:
    """Test MCP protocol message handling scenarios."""
    
    def test_tool_schema_validation(self):
        """Test that tool schemas are properly structured."""
        register_tools()
        tools = tools_registry.list_tools()
        
        for tool in tools:
            # Each tool should have required MCP fields
            assert hasattr(tool, 'name')
            assert hasattr(tool, 'description')
            assert hasattr(tool, 'inputSchema')
            
            # Schema should be valid JSON schema structure
            schema = tool.inputSchema
            assert schema.get("type") == "object"
            assert "properties" in schema
            
            # If required fields exist, they should be in properties
            if "required" in schema:
                for required_field in schema["required"]:
                    assert required_field in schema["properties"]


if __name__ == "__main__":
    pytest.main([__file__])