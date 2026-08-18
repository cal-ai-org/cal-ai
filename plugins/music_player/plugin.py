"""
Music Player Plugin Abstraction for Cal.
"""

from typing import Dict, Any
from cal.plugins.sdk import Plugin


class MusicPlayerPlugin(Plugin):
    name = "MusicPlayer"
    description = "Controls audio playback (play, pause, next, stop)."
    permissions = ["internet"]

    tool_schema = {
        "type": "object",
        "properties": {
            "command": {"type": "string", "description": "'play', 'pause', 'stop', or 'next'"},
            "track": {"type": "string", "description": "Track or song title"}
        },
        "required": ["command"]
    }

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.is_playing = False
        self.current_track = None

    async def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        cmd = arguments.get("command", "play")
        track = arguments.get("track", "Favorite Playlist")

        if cmd == "play":
            self.is_playing = True
            self.current_track = track
            return {"status": "playing", "track": self.current_track}
        elif cmd in ("pause", "stop"):
            self.is_playing = False
            return {"status": "stopped", "track": self.current_track}
        elif cmd == "next":
            self.current_track = "Next Stream Track"
            return {"status": "playing", "track": self.current_track}

        return {"is_playing": self.is_playing, "track": self.current_track}
