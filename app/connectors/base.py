"""Base class for external connectors."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

from app.core.bus import EventBus
from app.core.events import Message


class BaseConnector(ABC):
    def __init__(self, bus: EventBus) -> None:
        self.bus = bus

    @abstractmethod
    def start(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def handles(self) -> Iterable[str]:
        raise NotImplementedError

    @abstractmethod
    async def handle(self, message: Message) -> None:
        raise NotImplementedError
        raise NotImplementedError
