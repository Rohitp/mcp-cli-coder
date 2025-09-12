import logging
from typing import Any
from mcp.types import Tool, TextContent
from tools.base import ToolBase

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
        from controllers.gemini import gemini

        query = arguments["query"]
        gemini_controller = gemini.GeminiController()

        try:
            response = await gemini_controller.ask_gemini(query)
            return [TextContent(type="text", text=response)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error communicating with Gemini: {str(e)}")]