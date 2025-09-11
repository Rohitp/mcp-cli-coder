from abc import ABC, abstractmethod
from typing import Any
from mcp import Tool
from mcp.types import TextContent
from exceptions.exceptions import ValidationError


# A base class for all tools - provides common functionality like validation and execution
class ToolBase(ABC):

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description


    # A JSON schema describing the input arguments for the tool
    @property
    @abstractmethod
    def input_schema(self) -> dict[str, Any]:
       pass

    @abstractmethod
    async def execute(self, arguments: dict[str, Any]) -> list[TextContent]:
        pass


    # Validations are an optional array of parameters that can be sent as part of the required section of the schema
    def validate_arguments(self, arguments: dict[str, Any]) -> bool:
        
        schema = self.input_schema
        required_fields = schema.get("required", [])


        for field in required_fields:
            if field not in arguments:
                raise ValidationError(f"Missing required field: {field}")
            
        return True
    

    def to_tool_object(self) -> Tool:
        return Tool(
            name=self.name,
            description=self.description,
            inputSchema=self.input_schema,
        )
    

    async def call(self, arguments: dict[str, Any]) -> list[TextContent]:
        try:

            self.validate_arguments(arguments)

            result = await self.execute(arguments)

            if result.success:
                return [TextContent(type="text", text=result.content)]
            else:
                error_message = result.error_message or "Tool execution failed."
                return [TextContent(type="text", text=f"Error: {error_message}")]

        except ValidationError as ve:
            return [TextContent(type="text", text=f"Validation Error: {str(ve)}")]

        except Exception as e:
            return [TextContent(type="text", text=f"Unexpected Error: {str(e)}")]
