"""
Time Plugin for Cal.
"""

import time
from typing import Dict, Any
from cal.plugins.sdk import Plugin


class TimePlugin(Plugin):
    name = "Time"
    description = "Returns current local time and date."
    permissions = ["location"]

    tool_schema = {
        "type": "object",
        "properties": {},
        "required": []
    }

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        curr_time = time.strftime("%I:%M %p")
        curr_date = time.strftime("%A, %B %d, %Y")
        return {
            "time": curr_time,
            "date": curr_date,
            "timezone": time.tzname[0]
        }
