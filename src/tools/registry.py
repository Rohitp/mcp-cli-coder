from typing import Any
from mcp.types import Tool
import logging

logger = logging.getLogger(__name__)

class ToolsRegistry:
    def __init__(self):
        self.tools: dict[str, Tool] = {}

    def register_tool(self, tool: Tool):
        self.tools[tool.name] = tool

    def list_tools(self) -> list[Tool]:
        return list(self.tools.values())

    def get_tool(self, name: str) -> Tool | None:
        return self.tools.get(name)