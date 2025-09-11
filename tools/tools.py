from mcp.types import Tool, TextContent




def ping(message: str) -> list[TextContent]:
    return [TextContent(type="text", text="The server is running and received your message: "+message)]