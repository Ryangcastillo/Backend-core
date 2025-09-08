from __future__ import annotations

import asyncio
import sys
from typing import Optional

from app.core import (
    Settings,
    setup_logging,
    get_logger,
    EventBus,
    Channel,
    Message,
    discover_and_register_modules,
)


async def run_sample_workflow(bus: EventBus) -> None:
    logger = get_logger(__name__)
    handlers = bus.registry.get_handlers("guest.created")
    if not handlers:
        logger.warning("No guest.created handlers registered; sample workflow will not run")
        return
    sample_message = Message(
        type="guest.created",
        channel=Channel.API,
        payload={"guest_id": "guest-123", "first_name": "Alice", "last_name": "Smith"},
        correlation_id="demo-cor-1",
    )
    await bus.publish(sample_message)


async def main() -> None:
    settings = Settings.from_env()
    setup_logging(level=settings.log_level)
    logger = get_logger(__name__)
    logger.info("Starting modular backend", extra={"env": settings.env})

    bus = EventBus(instrumentation=settings.metrics_enabled)

    modules = discover_and_register_modules(bus)
    logger.info("Modules registered", extra={"modules": [m.__class__.__name__ for m in modules]})

    await run_sample_workflow(bus)

    logger.info("Modular backend initialisation complete")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Interrupted", file=sys.stderr)
