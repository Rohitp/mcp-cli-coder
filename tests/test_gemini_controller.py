import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import sys
import os

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from controllers.gemini import GeminiController


class TestGeminiController:
    
    def setup_method(self):
        """Setup method called before each test."""
        self.controller = GeminiController()
    
    @pytest.mark.asyncio
    async def test_is_available_success(self):
        """Test successful Gemini CLI availability check."""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate = AsyncMock(return_value=(b"Gemini CLI v1.0.0", b""))
        
        with patch('asyncio.create_subprocess_exec', return_value=mock_process), \
             patch('asyncio.wait_for', return_value=(b"Gemini CLI v1.0.0", b"")):
            result = await self.controller.is_available()
            assert result is True
    
    @pytest.mark.asyncio 
    async def test_is_available_not_found(self):
        """Test Gemini CLI not found scenario."""
        with patch('asyncio.create_subprocess_exec', side_effect=FileNotFoundError()):
            result = await self.controller.is_available()
            assert result is False
    
    @pytest.mark.asyncio
    async def test_is_available_timeout(self):
        """Test timeout during availability check."""
        mock_process = Mock()
        mock_process.communicate = AsyncMock()
        
        with patch('asyncio.create_subprocess_exec', return_value=mock_process), \
             patch('asyncio.wait_for', side_effect=asyncio.TimeoutError()):
            result = await self.controller.is_available()
            assert result is False
    
    @pytest.mark.asyncio
    async def test_ask_gemini_success(self):
        """Test successful Gemini query."""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate = AsyncMock(return_value=(b"AI response here", b""))
        
        with patch('asyncio.create_subprocess_exec', return_value=mock_process), \
             patch('asyncio.wait_for', return_value=(b"AI response here", b"")):
            result = await self.controller.ask_gemini("test query")
            assert result == "AI response here"
    
    @pytest.mark.asyncio
    async def test_ask_gemini_with_sandbox(self):
        """Test Gemini query with sandbox enabled."""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate = AsyncMock(return_value=(b"Sandboxed response", b""))
        
        with patch('asyncio.create_subprocess_exec', return_value=mock_process) as mock_exec, \
             patch('asyncio.wait_for', return_value=(b"Sandboxed response", b"")):
            await self.controller.ask_gemini("test query", sandbox=True)
            
            # Verify sandbox flag was added to command
            args, kwargs = mock_exec.call_args
            assert "-s" in args
    
    @pytest.mark.asyncio
    async def test_ask_gemini_error(self):
        """Test Gemini query with error response."""
        mock_process = Mock()
        mock_process.returncode = 1
        mock_process.communicate = AsyncMock(return_value=(b"", b"Error: Invalid query"))
        
        with patch('asyncio.create_subprocess_exec', return_value=mock_process), \
             patch('asyncio.wait_for', return_value=(b"", b"Error: Invalid query")):
            result = await self.controller.ask_gemini("invalid query")
            assert "Error communicating with Gemini: Error: Invalid query" in result
    
    @pytest.mark.asyncio
    async def test_ask_gemini_timeout(self):
        """Test Gemini query timeout."""
        mock_process = Mock()
        mock_process.communicate = AsyncMock()
        
        with patch('asyncio.create_subprocess_exec', return_value=mock_process), \
             patch('asyncio.wait_for', side_effect=asyncio.TimeoutError()):
            result = await self.controller.ask_gemini("test query")
            assert "Timeout while communicating with Gemini" in result
    
    @pytest.mark.asyncio
    async def test_analyze_success(self):
        """Test successful file/directory analysis."""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate = AsyncMock(return_value=(b"Analysis result", b""))
        
        with patch('asyncio.create_subprocess_exec', return_value=mock_process) as mock_exec, \
             patch('asyncio.wait_for', return_value=(b"Analysis result", b"")):
            result = await self.controller.analyze("analyze this", "/test/dir")
            
            # Verify correct working directory was used
            args, kwargs = mock_exec.call_args
            assert kwargs['cwd'] == "/test/dir"
            assert result == "Analysis result"
    
    @pytest.mark.asyncio
    async def test_analyze_with_custom_model(self):
        """Test analysis with custom model."""
        mock_process = Mock()
        mock_process.returncode = 0
        mock_process.communicate = AsyncMock(return_value=(b"Analysis with custom model", b""))
        
        with patch('asyncio.create_subprocess_exec', return_value=mock_process) as mock_exec, \
             patch('asyncio.wait_for', return_value=(b"Analysis with custom model", b"")):
            await self.controller.analyze("test prompt", "/test/dir", model="gemini-2.0-pro")
            
            # Verify custom model was used
            args, kwargs = mock_exec.call_args
            assert "--model" in args
            assert "gemini-2.0-pro" in args
    
    @pytest.mark.asyncio
    async def test_analyze_exception(self):
        """Test analysis with exception."""
        with patch('asyncio.create_subprocess_exec', side_effect=Exception("Process error")):
            result = await self.controller.analyze("test prompt", "/test/dir")
            assert "Error communicating with Gemini: Process error" in result


if __name__ == "__main__":
    pytest.main([__file__])