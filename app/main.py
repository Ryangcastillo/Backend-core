from __future__ import annotations

import asyncio
import os
import sys

from app.core import (
    Channel,
    EventBus,
    Message,
    Settings,
    discover_and_register_modules,
    get_logger,
    setup_logging,
)
from app.core.models import init_database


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


async def run_llm_demo(bus: EventBus) -> None:
    logger = get_logger(__name__)
    handlers = bus.registry.get_handlers("llm.generate")
    if not handlers:
        logger.info("No llm.generate handlers registered; skipping LLM demo")
        return

    result_captured: asyncio.Future[str] = asyncio.get_event_loop().create_future()

    async def on_result(msg: Message) -> None:
        if msg.type == "llm.result" and not result_captured.done():
            result_captured.set_result(str(msg.payload.get("output", "")))

    bus.subscribe(["llm.result"], on_result)

    await bus.publish(
        Message(
            type="llm.generate",
            channel=Channel.API,
            payload={"prompt": "Say hello from the modular backend."},
            correlation_id="demo-llm-1",
        )
    )

    try:
        output = await asyncio.wait_for(result_captured, timeout=2.0)
        logger.info("LLM demo output", extra={"output": output})
    except asyncio.TimeoutError:
        logger.warning("LLM demo timed out waiting for result")


async def main() -> None:
    settings = Settings.from_env()
    setup_logging(level=settings.log_level)
    logger = get_logger(__name__)
    logger.info("Starting modular backend", extra={"env": settings.env})

    # Initialize database
    database_url = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./backend.db")
    db_manager = init_database(database_url)
    await db_manager.init_db()
    logger.info("Database initialized", extra={"url": database_url})

    bus = EventBus(instrumentation=settings.metrics_enabled)

    modules = discover_and_register_modules(bus)
    logger.info("Modules registered", extra={"modules": [m.__class__.__name__ for m in modules]})

    await run_sample_workflow(bus)
    await run_llm_demo(bus)

    logger.info("Modular backend initialisation complete")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Interrupted", file=sys.stderr)
