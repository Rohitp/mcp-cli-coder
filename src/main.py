import asyncio
import logging
from typing import Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.server.models import InitializationOptions
from mcp.types import Tool, TextContent, ServerCapabilities
from tools.util_tools import PingTool
from utils.logging_config import setup_logging


# We can use FastMCP and handle boilerplate ourselves, but chosing Server to really get into the plumbing
app = Server("gemini-mcp")

# Initialize logging
setup_logging()

logger = logging.getLogger(__name__)

# The decorators handle returning a ListToolResult or CallToolResult as needed
@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="ping",
            description="A simple tool to check if the server is running.",
            inputSchema={
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "A message to send to the server, will be echoed back."
                    }
                },
                "required": []
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:

    match name:
        case "ping":
                logger.info(f"Ping tool called with arguments: {arguments}")
                return await PingTool().execute(arguments)
        case _:
                logger.warning(f"Unknown tool called: {name}")
                return [TextContent(type="text", text=f"Tool '{name}' is not implemented.")]
        


async def main():
    async with stdio_server() as (reader, writer):
        logger.info("Server started, waiting for connections...")
        await app.run(reader, writer, InitializationOptions(
            server_name="gemini-mcp",
            server_version="0.1.0",
            capabilities=ServerCapabilities(tools={})
        ))
        


if __name__ == "__main__":
    asyncio.run(main())
