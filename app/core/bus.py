"""Asynchronous event bus for inter‑module communication."""

from __future__ import annotations

import asyncio
import time
from typing import Iterable, List

from app.core.events import Message
from app.core.logging import bind_correlation_id, get_logger
from app.core.registry import Handler, Registry


class EventBus:
    """Dispatcher for event messages."""

    def __init__(self, registry: Registry | None = None, *, instrumentation: bool = True) -> None:
        self.registry = registry or Registry()
        self.instrumentation = instrumentation
        self._logger = get_logger(self.__class__.__name__)

    def subscribe(self, event_types: Iterable[str], handler: Handler) -> None:
        """Subscribe a handler to one or more event types."""
        self.registry.subscribe(event_types, handler)

    async def publish(self, message: Message) -> List[Exception]:
        """Publish a message to all subscribed handlers.

        Returns a list of exceptions raised by handlers, if any.
        """
        handlers = self.registry.get_handlers(message.type)
        print(f"DEBUG: Found {len(handlers)} handlers for event type '{message.type}'")
        if not handlers:
            self._logger.debug("No handlers registered for event", extra={"event_type": message.type})
            return []

        # Bind the correlation ID for logging/tracing during this dispatch
        bind_correlation_id(message.correlation_id)

        exceptions: List[Exception] = []

        async def _invoke(handler: Handler) -> None:
            start_time = time.perf_counter()
            try:
                await handler(message)
                duration = time.perf_counter() - start_time
                if self.instrumentation:
                    self._logger.info(
                        "Handler processed",
                        extra={
                            "event_type": message.type,
                            "handler": getattr(
                                handler, "__qualname__", repr(handler)
                            ),
                            "duration_ms": round(duration * 1000, 2),
                        },
                    )
            except Exception as exc:
                duration = time.perf_counter() - start_time
                exceptions.append(exc)
                self._logger.error(
                    "Error handling event",
                    extra={
                        "event_type": message.type,
                        "handler": getattr(handler, "__qualname__", repr(handler)),
                        "duration_ms": round(duration * 1000, 2),
                        "error_message": str(exc),
                    },
                )

        # Dispatch all handlers concurrently and await completion
        tasks = [asyncio.create_task(_invoke(h)) for h in handlers]
        await asyncio.gather(*tasks, return_exceptions=True)
        return exceptions
