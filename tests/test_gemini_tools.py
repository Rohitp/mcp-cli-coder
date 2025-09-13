import pytest
import tempfile
import os
import sys
from unittest.mock import Mock, patch, AsyncMock

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from tools.gemini_tools import AskGeminiTool, AnalyzeFileTool, AnalyzeDirectoryTool
from mcp.types import TextContent


class TestAskGeminiTool:
    
    def setup_method(self):
        """Setup method called before each test."""
        self.tool = AskGeminiTool()
    
    def test_tool_name_and_description(self):
        """Test tool name and description."""
        assert self.tool.name == "ask_gemini"
        assert "interact with the Gemini AI model" in self.tool.description.lower()
    
    def test_input_schema(self):
        """Test input schema structure."""
        schema = self.tool.input_schema
        assert schema["type"] == "object"
        assert "query" in schema["properties"]
        assert "model" in schema["properties"]
        assert "sandbox" in schema["properties"]
        assert "query" in schema["required"]
    
    def test_validate_arguments_success(self):
        """Test successful argument validation."""
        args = {"query": "What is the capital of France?"}
        assert self.tool.validate_arguments(args) is True
    
    def test_validate_arguments_missing_required(self):
        """Test validation with missing required field."""
        args = {"model": "gemini-1.5"}
        with pytest.raises(Exception):  # ValidationError
            self.tool.validate_arguments(args)
    
    @pytest.mark.asyncio
    async def test_execute_success(self):
        """Test successful tool execution."""
        mock_controller = Mock()
        mock_controller.ask_gemini = AsyncMock(return_value="The capital of France is Paris.")
        
        with patch('tools.gemini_tools.GeminiController', return_value=mock_controller):
            args = {
                "query": "What is the capital of France?",
                "model": "gemini-1.5-flash",
                "sandbox": False
            }
            result = await self.tool.execute(args)
            
            assert len(result) == 1
            assert isinstance(result[0], TextContent)
            assert result[0].text == "The capital of France is Paris."
            mock_controller.ask_gemini.assert_called_once_with("What is the capital of France?")
    
    @pytest.mark.asyncio
    async def test_execute_with_exception(self):
        """Test tool execution with exception."""
        mock_controller = Mock()
        mock_controller.ask_gemini = AsyncMock(side_effect=Exception("Connection failed"))
        
        with patch('tools.gemini_tools.gemini.GeminiController', return_value=mock_controller):
            args = {"query": "test query"}
            result = await self.tool.execute(args)
            
            assert len(result) == 1
            assert "Error communicating with Gemini" in result[0].text


class TestAnalyzeFileTool:
    
    def setup_method(self):
        """Setup method called before each test."""
        self.tool = AnalyzeFileTool()
    
    def test_tool_name_and_description(self):
        """Test tool name and description."""
        assert self.tool.name == "analyze_file"
        assert "analyze the contents of a file" in self.tool.description.lower()
    
    def test_input_schema(self):
        """Test input schema structure."""
        schema = self.tool.input_schema
        assert schema["type"] == "object"
        assert "file_path" in schema["properties"]
        assert "analysis_type" in schema["properties"]
        assert "prompt" in schema["properties"]
        assert "sandbox" in schema["properties"]
        assert set(schema["required"]) == {"file_path", "analysis_type", "prompt"}
    
    @pytest.mark.asyncio
    async def test_execute_success(self):
        """Test successful file analysis."""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.py') as temp_file:
            temp_file.write("print('Hello, World!')")
            temp_path = temp_file.name
        
        try:
            mock_controller = Mock()
            mock_controller.analyze = AsyncMock(return_value="This is a simple Python script that prints 'Hello, World!'")
            
            with patch('tools.gemini_tools.gemini.GeminiController', return_value=mock_controller):
                args = {
                    "file_path": temp_path,
                    "analysis_type": "summary",
                    "prompt": "Analyze this file",
                    "sandbox": False
                }
                result = await self.tool.execute(args)
                
                assert len(result) == 1
                assert isinstance(result[0], TextContent)
                assert "simple Python script" in result[0].text
                
                # Verify controller was called with correct parameters
                mock_controller.analyze.assert_called_once()
                call_args = mock_controller.analyze.call_args[0]
                assert "summary" in call_args[0]  # prompt contains analysis type
                assert os.path.dirname(temp_path) in call_args[1]  # working directory
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_execute_file_not_found(self):
        """Test file analysis with non-existent file."""
        args = {
            "file_path": "/non/existent/file.txt",
            "analysis_type": "summary",
            "prompt": "Analyze this file"
        }
        result = await self.tool.execute(args)
        
        assert len(result) == 1
        assert "Error: File not found" in result[0].text
    
    @pytest.mark.asyncio
    async def test_execute_with_sandbox(self):
        """Test file analysis with sandbox enabled."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.py') as temp_file:
            temp_file.write("import os")
            temp_path = temp_file.name
        
        try:
            mock_controller = Mock()
            mock_controller.analyze = AsyncMock(return_value="Analysis in sandbox")
            
            with patch('tools.gemini_tools.gemini.GeminiController', return_value=mock_controller):
                args = {
                    "file_path": temp_path,
                    "analysis_type": "security",
                    "prompt": "Check for security issues",
                    "sandbox": True
                }
                await self.tool.execute(args)
                
                # Verify sandbox flag was passed
                call_kwargs = mock_controller.analyze.call_args[1]
                assert call_kwargs.get("sandbox") is True
        finally:
            os.unlink(temp_path)


class TestAnalyzeDirectoryTool:
    
    def setup_method(self):
        """Setup method called before each test."""
        self.tool = AnalyzeDirectoryTool()
    
    def test_tool_name_and_description(self):
        """Test tool name and description."""
        assert self.tool.name == "analyze_directory"
        assert "analyze the contents of a directory" in self.tool.description.lower()
    
    def test_input_schema(self):
        """Test input schema structure."""
        schema = self.tool.input_schema
        assert schema["type"] == "object"
        assert "directory_path" in schema["properties"]
        assert "analysis_type" in schema["properties"]
        assert "prompt" in schema["properties"]
        assert "sandbox" in schema["properties"]
        assert set(schema["required"]) == {"directory_path", "analysis_type", "prompt"}
    
    @pytest.mark.asyncio
    async def test_execute_success(self):
        """Test successful directory analysis."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create some files in the temp directory
            with open(os.path.join(temp_dir, "test.py"), "w") as f:
                f.write("print('test')")
            with open(os.path.join(temp_dir, "README.md"), "w") as f:
                f.write("# Test Project")
            
            mock_controller = Mock()
            mock_controller.analyze = AsyncMock(return_value="This directory contains a Python project with 2 files.")
            
            with patch('tools.gemini_tools.gemini.GeminiController', return_value=mock_controller):
                args = {
                    "directory_path": temp_dir,
                    "analysis_type": "summary",
                    "prompt": "Summarize this project",
                    "sandbox": False
                }
                result = await self.tool.execute(args)
                
                assert len(result) == 1
                assert isinstance(result[0], TextContent)
                assert "Python project" in result[0].text
                
                # Verify controller was called with correct parameters
                mock_controller.analyze.assert_called_once()
                call_args = mock_controller.analyze.call_args[0]
                assert "summary" in call_args[0]  # prompt contains analysis type
                assert call_args[1] == temp_dir  # working directory
    
    @pytest.mark.asyncio
    async def test_execute_directory_not_found(self):
        """Test directory analysis with non-existent directory."""
        args = {
            "directory_path": "/non/existent/directory",
            "analysis_type": "summary",
            "prompt": "Analyze this directory"
        }
        result = await self.tool.execute(args)
        
        assert len(result) == 1
        assert "Error: Directory not found" in result[0].text
    
    @pytest.mark.asyncio
    async def test_execute_path_is_file(self):
        """Test directory analysis when path is actually a file."""
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_path = temp_file.name
        
        try:
            args = {
                "directory_path": temp_path,
                "analysis_type": "summary", 
                "prompt": "Analyze this directory"
            }
            result = await self.tool.execute(args)
            
            assert len(result) == 1
            assert "is not a directory" in result[0].text
        finally:
            os.unlink(temp_path)
    
    @pytest.mark.asyncio
    async def test_execute_with_exception(self):
        """Test directory analysis with exception."""
        with tempfile.TemporaryDirectory() as temp_dir:
            mock_controller = Mock()
            mock_controller.analyze = AsyncMock(side_effect=Exception("Analysis failed"))
            
            with patch('tools.gemini_tools.gemini.GeminiController', return_value=mock_controller):
                args = {
                    "directory_path": temp_dir,
                    "analysis_type": "summary",
                    "prompt": "Analyze this directory"
                }
                result = await self.tool.execute(args)
                
                assert len(result) == 1
                assert "Error analyzing directory" in result[0].text


if __name__ == "__main__":
    pytest.main([__file__])