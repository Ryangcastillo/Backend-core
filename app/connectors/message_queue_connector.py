"""Message Queue Connector using Redis for pub/sub messaging."""

from __future__ import annotations

import asyncio
import json
from typing import Any, Callable, Dict, Optional

import redis.asyncio as redis

from app.core.bus import EventBus
from app.core.events import Channel, Message
from app.core.logging import get_logger


class MessageQueueConnector:
    """Connector for Redis-based message queue operations."""

    def __init__(self, bus: EventBus) -> None:
        self.bus = bus
        self.redis: Optional[redis.Redis] = None
        self.pubsub: Optional[redis.client.PubSub] = None
        self._logger = get_logger(self.__class__.__name__)
        self._running = False
        self._subscriptions: Dict[str, Callable[[Dict[str, Any]], None]] = {}

    async def connect(
        self,
        host: str = "localhost",
        port: int = 6379,
        password: Optional[str] = None,
        db: int = 0,
    ) -> None:
        """Connect to Redis server."""
        try:
            self.redis = redis.Redis(
                host=host,
                port=port,
                password=password,
                db=db,
                decode_responses=True,
            )
            self.pubsub = self.redis.pubsub()
            self._logger.info("Redis connected", extra={"host": host, "port": port})
        except Exception as exc:
            self._logger.error("Redis connection failed", extra={"host": host, "port": port, "error": str(exc)})
            raise

    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        if self.pubsub:
            await self.pubsub.unsubscribe()
            await self.pubsub.close()
        if self.redis:
            await self.redis.close()
        self._logger.info("Redis disconnected")

    async def publish(self, channel: str, message: Dict[str, Any]) -> None:
        """Publish a message to a Redis channel."""
        if not self.redis:
            raise RuntimeError("Redis not connected")

        try:
            await self.redis.publish(channel, json.dumps(message))
            self._logger.debug("Message published to Redis", extra={"channel": channel, "message": message})
        except Exception as exc:
            self._logger.error("Failed to publish message", extra={"channel": channel, "error": str(exc)})
            raise

    async def subscribe(self, channel: str, handler: Callable[[Dict[str, Any]], None]) -> None:
        """Subscribe to a Redis channel."""
        if not self.pubsub:
            raise RuntimeError("Redis not connected")

        try:
            await self.pubsub.subscribe(channel)
            self._subscriptions[channel] = handler
            self._logger.info("Subscribed to Redis channel", extra={"channel": channel})

            # Start listening if not already running
            if not self._running:
                self._running = True
                asyncio.create_task(self._listen())

        except Exception as exc:
            self._logger.error("Failed to subscribe to channel", extra={"channel": channel, "error": str(exc)})
            raise

    async def unsubscribe(self, channel: str) -> None:
        """Unsubscribe from a Redis channel."""
        if not self.pubsub:
            raise RuntimeError("Redis not connected")

        try:
            await self.pubsub.unsubscribe(channel)
            if channel in self._subscriptions:
                del self._subscriptions[channel]
            self._logger.info("Unsubscribed from Redis channel", extra={"channel": channel})
        except Exception as exc:
            self._logger.error("Failed to unsubscribe from channel", extra={"channel": channel, "error": str(exc)})
            raise

    async def _listen(self) -> None:
        """Listen for incoming messages from subscribed channels."""
        try:
            while self._running and self.pubsub:
                message = await self.pubsub.get_message(ignore_subscribe_messages=True)
                if message:
                    channel = message["channel"]
                    data = json.loads(message["data"])

                    # Publish to event bus
                    await self.bus.publish(
                        Message(
                            type=f"redis.{channel}",
                            channel=Channel.CONNECTOR,
                            payload=data,
                        )
                    )

                    # Call registered handler if exists
                    if channel in self._subscriptions:
                        self._subscriptions[channel](data)

                    self._logger.debug("Redis message received", extra={"channel": channel, "data": data})

        except Exception as exc:
            self._logger.error("Redis listen error", extra={"error": str(exc)})
        finally:
            self._running = False

    async def set_key(self, key: str, value: Any, expire: Optional[int] = None) -> None:
        """Set a key-value pair in Redis."""
        if not self.redis:
            raise RuntimeError("Redis not connected")

        try:
            await self.redis.set(key, json.dumps(value), ex=expire)
            self._logger.debug("Redis key set", extra={"key": key})
        except Exception as exc:
            self._logger.error("Failed to set Redis key", extra={"key": key, "error": str(exc)})
            raise

    async def get_key(self, key: str) -> Optional[Any]:
        """Get a value from Redis by key."""
        if not self.redis:
            raise RuntimeError("Redis not connected")

        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as exc:
            self._logger.error("Failed to get Redis key", extra={"key": key, "error": str(exc)})
            raise
