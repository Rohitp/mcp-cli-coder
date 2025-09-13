import logging
from typing import Any
from mcp.types import Tool, TextContent
from tools.base import ToolBase
from controllers.gemini import gemini
import os



logger = logging.getLogger(__name__)

class AskGeminiTool(ToolBase):
    
    def __init__(self):
        super().__init__(name="ask_gemini", description="A tool to interact with the Gemini AI model. Use this to ask questions or get information from Gemini.")

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The question or prompt to send to the Gemini AI model.",
                },
                "model": {
                    "type": "string",
                    "description": "OPTIONAL - The Gemini model to use (e.g., 'gemini-1.5', 'gemini-2'). Defaults to 'gemini-1.5'.",
                },
                "sandbox": {
                    "type": "boolean",
                    "description": "OPTIONAL - Whether to use the Gemini sandbox environment. Defaults to False.",
                    "default": False,
                },
            },
            "required": ["query"],
        }

    async def execute(self, arguments: dict[str, Any]) -> list[TextContent]:

        query = arguments["query"]
        gemini_controller = gemini.GeminiController()

        try:
            response = await gemini_controller.ask_gemini(query)
            return [TextContent(type="text", text=response)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error communicating with Gemini: {str(e)}")]
        

class AnalyzeFileTool(ToolBase):
    def __init__(self):
        super().__init__(name="analyze_file", description="A tool to analyze the contents of a file and provide insights or summaries.")

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "The path to the file to be analyzed.",
                },
                "analysis_type": {
                    "type": "string",
                    "description": "The type of analysis to perform (e.g., 'summary', 'keywords', 'code review', 'bug detection').",
                },
                "sandbox": {
                    "type": "boolean",
                    "description": "OPTIONAL - Whether to use the Gemini sandbox environment. Defaults to False.",
                    "default": False,
                },
                "prompt": {
                    "type": "string",
                    "description": "A custom prompt to guide the analysis. If not provided, a default prompt based on analysis_type will be used.",
                },
            },
            "required": ["file_path", "analysis_type", "prompt"],
        }

    async def execute(self, arguments: dict[str, Any]) -> list[TextContent]:
        
        file_path = arguments["file_path"]
        analysis_type = arguments["analysis_type"]
        sandbox = arguments.get("sandbox", False)

        try:
            # Get absolute path and directory
            abs_file_path = os.path.abspath(file_path)
            file_dir = os.path.dirname(abs_file_path)
            file_name = os.path.basename(abs_file_path)
            
            # Check if file exists
            if not os.path.exists(abs_file_path):
                return [TextContent(type="text", text=f"Error: File not found at {file_path}")]
            
            # Create a structured prompt based on analysis type
            prompt = f"Please perform a {analysis_type} type of analysis on the file '{file_name}'. "

            # Use GeminiController with the file's directory as working directory
            gemini_controller = gemini.GeminiController()
            response = await gemini_controller.analyze(prompt, file_dir, sandbox=sandbox)

            return [TextContent(type="text", text=response)]
            
        except Exception as e:
            logger.error(f"Error analyzing file {file_path}: {e}")
            return [TextContent(type="text", text=f"Error analyzing file: {str(e)}")]
    

class AnalyzeDirectoryTool(ToolBase):
    def __init__(self):
        super().__init__(name="analyze_directory", description="A tool to analyze the contents of a directory and provide insights or summaries.")

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "directory_path": {
                    "type": "string",
                    "description": "The path to the directory to be analyzed.",
                },
                "analysis_type": {
                    "type": "string",
                    "description": "The type of analysis to perform (e.g., 'summary', 'file types', 'code review', 'bug detection').",
                },
                "sandbox": {
                    "type": "boolean",
                    "description": "OPTIONAL - Whether to use the Gemini sandbox environment. Defaults to False.",
                    "default": False,
                },
                "prompt": {
                    "type": "string",
                    "description": "A custom prompt to guide the analysis. If not provided, a default prompt based on analysis_type will be used.",
                },
            },
            "required": ["directory_path", "analysis_type", "prompt"],
        }

    async def execute(self, arguments: dict[str, Any]) -> list[TextContent]:
        directory_path = arguments["directory_path"]
        analysis_type = arguments["analysis_type"]
        prompt = arguments["prompt"]
        sandbox = arguments.get("sandbox", False)

        try:
            # Get absolute path 
            abs_dir_path = os.path.abspath(directory_path)
            
            # Check if directory exists
            if not os.path.exists(abs_dir_path):
                return [TextContent(type="text", text=f"Error: Directory not found at {directory_path}")]
            
            if not os.path.isdir(abs_dir_path):
                return [TextContent(type="text", text=f"Error: Path {directory_path} is not a directory")]

            # Create a structured prompt based on analysis type
            full_prompt = f"Please perform a {analysis_type} analysis on this directory. {prompt}"

            # Use GeminiController with the directory as working directory
            gemini_controller = gemini.GeminiController()
            response = await gemini_controller.analyze(full_prompt, abs_dir_path, sandbox=sandbox)

            return [TextContent(type="text", text=response)]
            
        except Exception as e:
            logger.error(f"Error analyzing directory {directory_path}: {e}")
            return [TextContent(type="text", text=f"Error analyzing directory: {str(e)}")]