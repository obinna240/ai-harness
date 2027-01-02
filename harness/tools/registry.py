"""Tool registy stores tools, generates schemas and dispatches calls to tools."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Type, Callable
from pydantic import TypeAdapter
import inspect


@dataclass
class Tool:
    """Represents a tool with its metadata and callable function."""
    name: str
    description: str
    function: Callable
    schema: dict

    def __post_init__(self):
        """Generate the schema for the tool's function if not provided."""
        if self.schema is None:
            self.schema = self.generate_schema()

    def generate_schema(self) -> Dict[str, Any]:
        """Generate a JSON schema for the tool's function signature."""
        sig = inspect.signature(self.function)
        properties = {}
        required = []

        for name, param in sig.parameters.items():
            param_type = param.annotation if param.annotation != inspect.Parameter.empty else str
            type_adapter = TypeAdapter(param_type)
            properties[name] = type_adapter.json_schema()
            if param.default == inspect.Parameter.empty:
                required.append(name)

        return {
            "type": "object",
            "properties": properties,
            "required": required,
        }
    
class ToolRegistry:
    """Registry for managing tools. Holds tools, exposes their schemas, dispatches incoming calls to the appropriate tool."""
    def __init__(self) -> None:
        self._tools: Dict[str, Tool] = {}

    def register(
        self,
        tool: Tool | str,
        description: Optional[str] = None,
        func: Optional[Callable] = None,
        schema: Optional[dict] = None,
    ) -> None:
        """Register a Tool or its name, description, callable, and schema."""
        if isinstance(tool, str):
            if description is None or func is None:
                raise TypeError("description and func are required when registering by name")
            tool = Tool(name=tool, description=description, function=func, schema=schema)
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered.")
        self._tools[tool.name] = tool

    def get_schemas(self) -> List[dict]:
        """
            Return the schemas of all registered tools.
            Return the schemas in the open ai required format {"type": "function}
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.schema
                },

            }
            for tool in self._tools.values()
            
            ]

    def dispatch(self, name: str, arguments:dict[str, Any]) -> str:
        """Dispatch a call to the appropriate tool based on its name and return a string response."""
        if name not in self._tools:
            return f"error: unknown tool '{name}'"
        try:
            result = self._tools[name].function(**arguments)
            return str(result)
        except Exception as e:
            return f"error: {type(e).__name__}: {e}"
        

    def get_tool(self, name: str) -> Tool:
        """Retrieve a tool by its name."""
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' is not registered.")
        return self._tools[name]

    def list_tools(self) -> List[Dict[str, Any]]:
        """List all registered tools with their metadata."""
        return [{"name": tool.name, "description": tool.description, "schema": tool.schema} for tool in self._tools.values()]

    def call_tool(self, name: str, **kwargs) -> Any:
        """Call a registered tool with the provided arguments."""
        tool = self.get_tool(name)
        return tool.function(**kwargs)
    
registry = ToolRegistry()

def tool(func: Callable) -> Callable:
    """Decorator to register a function as a tool in the registry."""
    name = func.__name__
    description = inspect.getdoc(func) or "No description provided."
    # description = func.__doc__ or "No description provided."
    
    # Schema will be generated automatically if not provided
    schema = TypeAdapter(func).json_schema()
    
    registry.register(Tool(
        name=name, 
        description=description, 
        function=func, 
        schema=schema))
    return func
