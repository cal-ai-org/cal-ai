"""
Calculator Plugin for Cal.
"""

import math
import ast
from typing import Dict, Any
from cal.plugins.sdk import Plugin


class CalculatorPlugin(Plugin):
    name = "Calculator"
    description = "Evaluates mathematical expressions."
    permissions = []

    tool_schema = {
        "type": "object",
        "properties": {
            "expression": {"type": "string", "description": "Mathematical expression (e.g. 15 * 4 + sqrt(16))"}
        },
        "required": ["expression"]
    }

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        expr = arguments.get("expression", "")
        try:
            # Safe evaluation using math dict
            allowed_names = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
            result = eval(expr, {"__builtins__": None}, allowed_names)
            return {"expression": expr, "result": result}
        except Exception as exc:
            return {"expression": expr, "error": f"Failed to evaluate expression: {exc}"}
