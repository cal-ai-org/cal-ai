"""
Lightweight Asynchronous HTTP and WebSocket Web Server.
Hosts Cal REST API endpoints and embedded web dashboard UI.
"""

import asyncio
import json
from http import HTTPStatus
from typing import Dict, Any, Callable, Awaitable
from cal.networking.api import APIHandler
from cal.core.logging import get_logger

logger = get_logger(__name__)


class APIServer:
    """Async socket-level HTTP server for dashboard and remote API control."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8080, api_handler: APIHandler | None = None, html_content: str = "") -> None:
        self.host = host
        self.port = port
        self.api_handler = api_handler
        self.html_content = html_content
        self._server: asyncio.Server | None = None

    async def start(self) -> None:
        """Start async server listening on host:port."""
        self._server = await asyncio.start_server(self._handle_client, self.host, self.port)
        logger.info("Cal HTTP & Web Dashboard Server listening", host=self.host, port=self.port)

    async def stop(self) -> None:
        """Stop server."""
        if self._server:
            self._server.close()
            await self._server.wait_closed()
            logger.info("Cal Web Server stopped.")

    async def _handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            request_line = await reader.readline()
            if not request_line:
                writer.close()
                return

            line_str = request_line.decode("utf-8", errors="ignore").strip()
            parts = line_str.split(" ")
            if len(parts) < 2:
                writer.close()
                return

            method, path = parts[0], parts[1]

            # Read headers
            content_length = 0
            while True:
                header_line = await reader.readline()
                if not header_line or header_line == b"\r\n":
                    break
                header_str = header_line.decode("utf-8", errors="ignore").strip()
                if header_str.lower().startswith("content-length:"):
                    content_length = int(header_str.split(":")[1].strip())

            body_data = {}
            if content_length > 0:
                raw_body = await reader.readexactly(content_length)
                try:
                    body_data = json.loads(raw_body.decode("utf-8"))
                except Exception:
                    pass

            if path in ("/", "/dashboard"):
                # Serve embedded dashboard HTML page
                response_bytes = self.html_content.encode("utf-8")
                headers = (
                    "HTTP/1.1 200 OK\r\n"
                    "Content-Type: text/html; charset=utf-8\r\n"
                    f"Content-Length: {len(response_bytes)}\r\n"
                    "Connection: close\r\n\r\n"
                )
                writer.write(headers.encode("utf-8") + response_bytes)
            elif path.startswith("/api/") and self.api_handler:
                res_dict = await self.api_handler.handle_request(path, method, body_data)
                res_bytes = json.dumps(res_dict).encode("utf-8")
                headers = (
                    "HTTP/1.1 200 OK\r\n"
                    "Content-Type: application/json; charset=utf-8\r\n"
                    f"Content-Length: {len(res_bytes)}\r\n"
                    "Connection: close\r\n\r\n"
                )
                writer.write(headers.encode("utf-8") + res_bytes)
            else:
                writer.write(b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")

            await writer.drain()
        except Exception as exc:
            logger.error("Error handling HTTP client connection", error=str(exc))
        finally:
            writer.close()
