from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

from app.core.bus import EventBus
from app.core.events import Message


class BaseModule(ABC):
    """Abstract base class for all modules."""

    def __init__(self, bus: EventBus) -> None:
        """Initialise the module with a reference to the event bus."""
        self.bus = bus

    @abstractmethod
    def handles(self) -> Iterable[str]:
        """Return an iterable of event types this module handles."""
        raise NotImplementedError

    @abstractmethod
    async def handle(self, message: Message) -> None:
        """Process an incoming event."""
        raise NotImplementedError
