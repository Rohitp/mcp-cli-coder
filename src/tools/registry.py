from typing import Any
import logging
from mcp.types import Tool, TextContent
from tools.base import ToolBase



logger = logging.getLogger(__name__)


# Acts as a holder class for the registry. This makes the logic in call_tools and list_tools cleaner.
class ToolsRegistry:
    def __init__(self):
        self.tools: dict[str, ToolBase] = {}

    def register_tool(self, tool: ToolBase):
        self.tools[tool.name] = tool

    def list_tools(self) -> list[Tool]:
        return [tool.to_tool_object() for tool in self.tools.values()]


    def get_tool(self, name: str) -> ToolBase | None:
        return self.tools.get(name)
    
    def get_tool_names(self) -> list[str]:
        return list(self.tools.keys())

    async def execute_tool(self, name: str, arguments: dict[str, Any]) -> list[TextContent]:
        tool = self.get_tool(name)
        if tool is None:
            return [TextContent(type="text", text=f"Tool '{name}' not found in registry.")]
        return await tool.call(arguments)
    


tools_registry = ToolsRegistry()