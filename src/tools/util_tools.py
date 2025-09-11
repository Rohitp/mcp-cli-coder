import logging
from typing import Any
from mcp.types import Tool, TextContent
from tools.base import ToolBase

logger = logging.getLogger(__name__)

class PingTool(ToolBase):

    def __init__(self):
        super().__init__(name="ping", description="A simple tool to check if the server is running. Returns the message you send to it with a timestamp")

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "message": {
                    "type": "string",
                    "description": "A message to send to the server, will be echoed back.",
                },
            },
            "required": [],
        }

    async def execute(self, arguments: dict[str, Any]) -> list[TextContent]:
        message = arguments.get("message", "Hello, MCP!")
        logger.info(f"Ping tool executed with message: {message}")
        return [TextContent(type="text", text="The server is running and received your message: "+message), TextContent(type="text", text="Timestamp: "+str(__import__('datetime').datetime.now()))]




def ping(message: str) -> list[TextContent]:
    return [TextContent(type="text", text="The server is running and received your message: "+message)]