"""
REST & WebSocket API Endpoints for Cal.
Exposes JSON endpoints for system status, plugin management, live interaction, and configuration updates.
"""

import json
from typing import Dict, Any, Callable, Awaitable
from cal.core.logging import get_logger

logger = get_logger(__name__)


class APIHandler:
    """Dispatches HTTP REST and WebSocket requests to system handlers."""

    def __init__(
        self,
        get_status_fn: Callable[[], Dict[str, Any]],
        get_plugins_fn: Callable[[], list[Dict[str, str]]],
        interact_fn: Callable[[str], Awaitable[str]],
        get_metrics_fn: Callable[[], Dict[str, Any]],
    ) -> None:
        self.get_status_fn = get_status_fn
        self.get_plugins_fn = get_plugins_fn
        self.interact_fn = interact_fn
        self.get_metrics_fn = get_metrics_fn

    async def handle_request(self, path: str, method: str = "GET", body: Dict[str, Any] | None = None) -> Dict[str, Any]:
        """Route request by URL path."""
        if path == "/api/v1/status":
            return {"status": "ok", "system": self.get_status_fn()}

        if path == "/api/v1/plugins":
            return {"status": "ok", "plugins": self.get_plugins_fn()}

        if path == "/api/v1/metrics":
            return {"status": "ok", "metrics": self.get_metrics_fn()}

        if path == "/api/v1/interact" and method == "POST":
            prompt = (body or {}).get("text", "")
            response_text = await self.interact_fn(prompt)
            return {"status": "ok", "prompt": prompt, "response": response_text}

        return {"status": "error", "message": f"Endpoint '{path}' not found."}
