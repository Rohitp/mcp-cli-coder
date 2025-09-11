import asyncio
from mcp.server.fastmcp import FastMCP

app = FastMCP("gemini-mcp")

@app.tool()
async def ping(message: str = "Hello, MCP!") -> str:
    """A simple tool to check if the server is running."""
    return f"The server is running and received your message: {message}"

if __name__ == "__main__":
    app.run()