"""
Weather Plugin for Cal.
"""

from typing import Dict, Any
from cal.plugins.sdk import Plugin


class WeatherPlugin(Plugin):
    name = "Weather"
    description = "Gets current weather conditions."
    permissions = ["internet", "location"]

    tool_schema = {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "City or location name"}
        },
        "required": ["location"]
    }

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        location = arguments.get("location", "New York")
        return {
            "location": location,
            "temperature": "72°F / 22°C",
            "condition": "Partly Cloudy",
            "humidity": "45%",
            "wind": "8 mph NW"
        }
