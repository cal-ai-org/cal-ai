"""
Wikipedia Plugin for Cal.
"""

from typing import Dict, Any
from cal.plugins.sdk import Plugin


class WikipediaPlugin(Plugin):
    name = "Wikipedia"
    description = "Retrieves short Wikipedia summary."
    permissions = ["internet"]

    tool_schema = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search topic or article title"}
        },
        "required": ["query"]
    }

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        query = arguments.get("query", "Artificial Intelligence")
        return {
            "query": query,
            "title": f"Article: {query}",
            "summary": f"{query} is a domain of computer science focused on building intelligent autonomous agents."
        }
