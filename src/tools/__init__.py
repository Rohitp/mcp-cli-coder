from .registry import ToolsRegistry, tools_registry
from .util_tools import PingTool




# Whenever we add a new tool, we need to register it here
def register_tools() -> ToolsRegistry:

    tools = [PingTool()]

    for tool in tools:
        tools_registry.register_tool(tool)

    return tools_registry