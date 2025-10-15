from __future__ import annotations
from typing import Dict, Any, Callable

class MCPTool:
    def __init__(self, name: str, handler: Callable[[Dict[str,Any]], Any], description: str = ""):
        self.name = name
        self.description = description
        self._handler = handler

    def invoke(self, params: Dict[str, Any]) -> Any:
        return self._handler(params)

class MCPClient:
    def __init__(self):
        self._tools: Dict[str, MCPTool] = {}

    def register(self, tool: MCPTool):
        self._tools[tool.name] = tool

    def call(self, tool_name: str, params: Dict[str, Any]) -> Any:
        if tool_name not in self._tools:
            raise KeyError(f"MCP tool not found: {tool_name}")
        return self._tools[tool_name].invoke(params)

mcp = MCPClient()

# demo tools
mcp.register(MCPTool(
    name="text.upper",
    description="Uppercase some text",
    handler=lambda p: str(p.get("text","")).upper()
))
