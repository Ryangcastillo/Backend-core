"""WebSocket Connector for real-time bidirectional communication."""

from __future__ import annotations

import asyncio
import json
from typing import Any, Callable, Dict, Optional

import aiohttp
from aiohttp import WSMsgType

from app.core.bus import EventBus
from app.core.events import Channel, Message
from app.core.logging import get_logger


class WebSocketConnector:
    """Connector for WebSocket connections."""

    def __init__(self, bus: EventBus) -> None:
        self.bus = bus
        self.ws: Optional[aiohttp.ClientWebSocketResponse] = None
        self._logger = get_logger(self.__class__.__name__)
        self._message_handlers: Dict[str, Callable[[Dict[str, Any]], None]] = {}
        self._running = False

    async def connect(self, url: str, headers: Optional[Dict[str, str]] = None) -> None:
        """Connect to a WebSocket server."""
        try:
            session = aiohttp.ClientSession()
            self.ws = await session.ws_connect(url, headers=headers)
            self._logger.info("WebSocket connected", extra={"url": url})
            self._running = True
            # Start listening for messages
            asyncio.create_task(self._listen())
        except Exception as exc:
            self._logger.error("WebSocket connection failed", extra={"url": url, "error": str(exc)})
            raise

    async def disconnect(self) -> None:
        """Disconnect from the WebSocket server."""
        self._running = False
        if self.ws:
            await self.ws.close()
            self._logger.info("WebSocket disconnected")

    async def send_message(self, message: Dict[str, Any]) -> None:
        """Send a message to the WebSocket server."""
        if not self.ws:
            raise RuntimeError("WebSocket not connected")

        try:
            await self.ws.send_json(message)
            self._logger.debug("WebSocket message sent", extra={"message": message})
        except Exception as exc:
            self._logger.error("Failed to send WebSocket message", extra={"error": str(exc)})
            raise

    def register_handler(self, message_type: str, handler: Callable[[Dict[str, Any]], None]) -> None:
        """Register a handler for incoming messages of a specific type."""
        self._message_handlers[message_type] = handler
        self._logger.info("WebSocket handler registered", extra={"message_type": message_type})

    async def _listen(self) -> None:
        """Listen for incoming WebSocket messages."""
        try:
            while self._running and self.ws:
                msg = await self.ws.receive()

                if msg.type == WSMsgType.TEXT:
                    try:
                        data = json.loads(msg.data)
                        message_type = data.get("type", "unknown")

                        # Publish to event bus
                        await self.bus.publish(
                            Message(
                                type=f"websocket.{message_type}",
                                channel=Channel.CONNECTOR,
                                payload=data,
                            )
                        )

                        # Call registered handler if exists
                        if message_type in self._message_handlers:
                            self._message_handlers[message_type](data)

                        self._logger.debug("WebSocket message received", extra={"data": data})

                    except json.JSONDecodeError as exc:
                        self._logger.error("Invalid JSON in WebSocket message", extra={"data": msg.data, "error": str(exc)})

                elif msg.type == WSMsgType.ERROR:
                    self._logger.error("WebSocket error", extra={"error": str(self.ws.exception())})
                    break

                elif msg.type == WSMsgType.CLOSED:
                    self._logger.info("WebSocket connection closed")
                    break

        except Exception as exc:
            self._logger.error("WebSocket listen error", extra={"error": str(exc)})
        finally:
            await self.disconnect()
