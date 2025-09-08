import asyncio
import os
import sys

import pytest

# Ensure the repository root is on sys.path so `import app` works when running pytest.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.core import EventBus, discover_and_register_modules
from app.core.events import Channel, Message


@pytest.mark.asyncio
async def test_guest_module_smoke():
    bus = EventBus()

    # Future that will be set when guest.processed is published
    loop = asyncio.get_event_loop()
    fut = loop.create_future()

    async def on_processed(message: Message):
        if not fut.done():
            fut.set_result(message.payload.get("guest_id"))

    # subscribe test handler for guest.processed
    bus.subscribe(["guest.processed"], on_processed)

    modules = discover_and_register_modules(bus)
    assert modules, "No modules were discovered"

    await bus.publish(
        Message(
            type="guest.created",
            channel=Channel.API,
            payload={"guest_id": "guest-123"},
            correlation_id="test-cor",
        )
    )

    result = await asyncio.wait_for(fut, timeout=2.0)
    assert result == "guest-123"
