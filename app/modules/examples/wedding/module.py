from __future__ import annotations

import asyncio
from typing import Iterable

from app.core.bus import EventBus
from app.core.events import Channel, Message
from app.core.logging import get_logger
from app.core.models import Guest, get_database_manager
from app.modules.base import BaseModule


class GuestModule(BaseModule):
    def __init__(self, bus: EventBus) -> None:
        super().__init__(bus)
        self._logger = get_logger(self.__class__.__name__)

    def handles(self) -> Iterable[str]:
        return ("guest.created",)

    async def handle(self, message: Message) -> None:
        guest_id = message.payload.get("guest_id")
        first_name = message.payload.get("first_name")
        last_name = message.payload.get("last_name")
        
        self._logger.info(
            "Processing new guest",
            extra={"guest_id": guest_id, "event": message.type},
        )
        
        # Save to database
        try:
            db_manager = get_database_manager()
            self._logger.info("Got database manager", extra={"guest_id": guest_id})
            session = await db_manager.get_session()
            self._logger.info("Got database session", extra={"guest_id": guest_id})
            async with session:
                guest = Guest(
                    guest_id=guest_id,
                    first_name=first_name,
                    last_name=last_name,
                )
                session.add(guest)
                await session.commit()
                self._logger.info("Guest saved to database", extra={"guest_id": guest_id})
        except Exception as exc:
            self._logger.error("Failed to save guest to database", extra={"guest_id": guest_id, "error": str(exc)})
            import traceback
            self._logger.error("Traceback", extra={"traceback": traceback.format_exc()})
        
        await asyncio.sleep(0.1)
        processed_message = Message(
            type="guest.processed",
            channel=Channel.MODULE,
            payload={"guest_id": guest_id},
            correlation_id=message.correlation_id or message.id,
        )
        await self.bus.publish(processed_message)
