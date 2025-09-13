from .registry import ToolsRegistry, tools_registry
from .util_tools import PingTool
from .gemini_tools import AskGeminiTool, AnalyzeFileTool, AnalyzeDirectoryTool




# Whenever we add a new tool, we need to register it here
def register_tools() -> ToolsRegistry:

    tools = [PingTool(), AskGeminiTool(), AnalyzeFileTool(), AnalyzeDirectoryTool()]

    for tool in tools:
        tools_registry.register_tool(tool)

    return tools_registry