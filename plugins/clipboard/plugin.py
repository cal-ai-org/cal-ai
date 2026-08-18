"""
Clipboard Plugin for Cal.
"""

from typing import Dict, Any
from cal.plugins.sdk import Plugin


class ClipboardPlugin(Plugin):
    name = "Clipboard"
    description = "Reads and writes system clipboard text."
    permissions = ["clipboard"]

    tool_schema = {
        "type": "object",
        "properties": {
            "action": {"type": "string", "description": "'get' or 'set'"},
            "text": {"type": "string", "description": "Text to set to clipboard"}
        },
        "required": ["action"]
    }

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._clip_buffer = "Sample clipboard contents."

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        action = arguments.get("action", "get")
        if action == "set":
            text = arguments.get("text", "")
            self._clip_buffer = text
            return {"status": "success", "message": "Clipboard updated."}

        return {"clipboard": self._clip_buffer}
