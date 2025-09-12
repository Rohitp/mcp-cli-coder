import asyncio
import logging
from typing import Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.server.models import InitializationOptions
from mcp.types import Tool, TextContent, ServerCapabilities
from utils.logging_config import setup_logging
from tools.registry import tools_registry
from tools import register_tools


# We can use FastMCP and handle boilerplate ourselves, but chosing Server to really get into the plumbing
app = Server("gemini-mcp")

# Initialize logging
setup_logging()

logger = logging.getLogger(__name__)

# The decorators handle returning a ListToolResult or CallToolResult as needed
@app.list_tools()
async def list_tools() -> list[Tool]:

    tools = tools_registry.list_tools()
    logger.debug(f"Listing tools: {[tool.name for tool in tools]}")
    return tools
 

@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:

    logger.info(f"Tool called: {name} with arguments: {arguments}")
    return await tools_registry.execute_tool(name, arguments)


async def main():

    register_tools()

    try:
        async with stdio_server() as (reader, writer):
            logger.info("Server started, waiting for connections...")
            await app.run(reader, writer, InitializationOptions(
                server_name="gemini-mcp",
                server_version="0.1.0",
            capabilities=ServerCapabilities(tools={})
        ))

    # Need to figure out why this isn't intercepting the keyboardinterrupt. Most likely because it's inside an async context manager
    except KeyboardInterrupt:
        logger.info("Server stopped by user.")
    except Exception as e:
        logger.exception(f"Unhandled exception in main: {e}")
        


if __name__ == "__main__":

    GeminiController = __import__('controllers.gemini').gemini.GeminiController
    gemini_controller = GeminiController()
    available = asyncio.run(gemini_controller.is_available())
    # asyncio.run(main())

