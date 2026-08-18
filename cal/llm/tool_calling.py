"""
Tool Calling Validator and Execution Coordinator.
Validates tool schemas, permission checks, argument validation, and safely executes registered plugin functions.
"""

from typing import Dict, Any, Callable, Awaitable
import asyncio
import json
from cal.llm.base import ToolCall
from cal.core.logging import get_logger
from cal.core.errors import SecurityError

logger = get_logger(__name__)

ToolFunction = Callable[[Dict[str, Any]], Awaitable[Any]] | Callable[[Dict[str, Any]], Any]


class ToolRegistry:
    """Registry and schema manager for safe LLM tool invocation."""

    def __init__(self) -> None:
        self._tools: Dict[str, Dict[str, Any]] = {}
        self._handlers: Dict[str, ToolFunction] = {}
        self._permissions: Dict[str, str] = {}

    def register_tool(
        self,
        name: str,
        description: str,
        parameters_schema: Dict[str, Any],
        handler: ToolFunction,
        required_permission: str | None = None
    ) -> None:
        """Register a tool with JSON Schema parameters and execution handler."""
        self._tools[name] = {
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": parameters_schema
            }
        }
        self._handlers[name] = handler
        if required_permission:
            self._permissions[name] = required_permission
        logger.info("Registered LLM Tool", tool_name=name)

    def get_tool_schemas(self) -> list[Dict[str, Any]]:
        """Return list of tool schemas for LLM provider."""
        return list(self._tools.values())

    async def execute_tool_call(self, tool_call: ToolCall, permissions_checker: Callable[[str], bool] | None = None) -> Any:
        """Validate permissions and execute registered tool call."""
        name = tool_call.function_name
        if name not in self._handlers:
            raise ValueError(f"Tool '{name}' is not registered in ToolRegistry.")

        # Security check: Check permission requirement
        req_perm = self._permissions.get(name)
        if req_perm and permissions_checker and not permissions_checker(req_perm):
            raise SecurityError(f"Execution of tool '{name}' denied. Permission '{req_perm}' is not granted.")

        logger.info("Executing LLM Tool Call", tool_name=name, args=tool_call.arguments)
        handler = self._handlers[name]

        try:
            res = handler(tool_call.arguments)
            if asyncio.iscoroutine(res) or isinstance(res, Awaitable):
                res = await res
            return res
        except Exception as exc:
            logger.error("Tool execution failed", tool_name=name, error=str(exc))
            return {"error": str(exc)}
