"""
Notes Plugin for Cal.
"""

import json
from pathlib import Path
from typing import Dict, Any
from cal.plugins.sdk import Plugin


class NotesPlugin(Plugin):
    name = "Notes"
    description = "Saves and lists user notes."
    permissions = ["filesystem"]

    tool_schema = {
        "type": "object",
        "properties": {
            "action": {"type": "string", "description": "'add' or 'list'"},
            "content": {"type": "string", "description": "Note content string"}
        },
        "required": ["action"]
    }

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.notes_file = Path("notes.json")

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        action = arguments.get("action", "list")
        notes = []
        if self.notes_file.exists():
            try:
                with open(self.notes_file, "r", encoding="utf-8") as f:
                    notes = json.load(f)
            except Exception:
                notes = []

        if action == "add":
            content = arguments.get("content", "")
            if content:
                notes.append(content)
                with open(self.notes_file, "w", encoding="utf-8") as f:
                    json.dump(notes, f)
                return {"status": "success", "message": f"Saved note: '{content}'"}
            return {"status": "error", "message": "No content provided"}

        return {"notes": notes, "total": len(notes)}
