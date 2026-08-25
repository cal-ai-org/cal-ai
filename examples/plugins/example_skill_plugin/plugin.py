"""
Example Skill/Tool Plugin.
Demonstrates defining a custom tool schema and execution handler.
"""

from typing import Dict, Any
from cal.plugins.sdk import SkillPlugin


class GreetingSkillPlugin(SkillPlugin):
    name = "GreetingSkill"
    description = "Generates a personalized greeting message."

    tool_schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "Name of the user to greet"}
        },
        "required": ["name"]
    }

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        user_name = arguments.get("name", "Friend")
        prefix = self.config.get("default_greeting", "Hello")
        emoji = self.config.get("emoji", "✨")
        return {"greeting": f"{emoji} {prefix}, {user_name}!"}
