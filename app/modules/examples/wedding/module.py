from __future__ import annotations

import asyncio
from typing import Iterable

from app.core.bus import EventBus
from app.core.events import Channel, Message
from app.core.logging import get_logger
from app.modules.base import BaseModule


class GuestModule(BaseModule):
    def __init__(self, bus: EventBus) -> None:
        super().__init__(bus)
        self._logger = get_logger(self.__class__.__name__)

    def handles(self) -> Iterable[str]:
        return ("guest.created",)

    async def handle(self, message: Message) -> None:
        guest_id = message.payload.get("guest_id")
        self._logger.info(
            "Processing new guest",
            extra={"guest_id": guest_id, "event": message.type},
        )
        await asyncio.sleep(0.1)
        processed_message = Message(
            type="guest.processed",
            channel=Channel.MODULE,
            payload={"guest_id": guest_id},
            correlation_id=message.correlation_id or message.id,
        )
        await self.bus.publish(processed_message)
