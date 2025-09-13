import logging
from typing import Any
from mcp.types import Tool, TextContent
from tools.base import ToolBase
from controllers.gemini import gemini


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
            },
            "required": ["file_path", "analysis_type"],
        }

    async def execute(self, arguments: dict[str, Any]) -> list[TextContent]:
        file_path = arguments["file_path"]
        analysis_type = arguments["analysis_type"]

        # Placeholder for actual file analysis logic
        # In a real implementation, you would read the file and perform the requested analysis
        analysis_result = f"Performed {analysis_type} analysis on file at {file_path}."

        return [TextContent(type="text", text=analysis_result)]
    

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
            },
            "required": ["directory_path", "analysis_type"],
        }

    async def execute(self, arguments: dict[str, Any]) -> list[TextContent]:
        directory_path = arguments["directory_path"]
        analysis_type = arguments["analysis_type"]

        # Placeholder for actual directory analysis logic
        # In a real implementation, you would read the directory contents and perform the requested analysis
        analysis_result = f"Performed {analysis_type} analysis on directory at {directory_path}."

        return [TextContent(type="text", text=analysis_result)]