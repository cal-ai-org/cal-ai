"""
File Search Plugin for Cal.
"""

from pathlib import Path
from typing import Dict, Any
from cal.plugins.sdk import Plugin


class FileSearchPlugin(Plugin):
    name = "FileSearch"
    description = "Searches for matching files in directory."
    permissions = ["filesystem"]

    tool_schema = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "File search pattern e.g. '*.py' or 'cal'"},
            "directory": {"type": "string", "description": "Target root directory"}
        },
        "required": ["query"]
    }

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        query = arguments.get("query", "*")
        root_dir = Path(arguments.get("directory", "."))

        matches = []
        if root_dir.exists():
            for p in root_dir.rglob(f"*{query}*"):
                if len(matches) >= 10:
                    break
                matches.append(str(p))

        return {"query": query, "matches": matches, "count": len(matches)}
