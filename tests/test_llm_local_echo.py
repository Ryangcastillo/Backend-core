import asyncio
import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.core import EventBus, discover_and_register_modules
from app.core.events import Channel, Message


@pytest.mark.asyncio
async def test_llm_local_echo_smoke(monkeypatch):
    # Ensure local echo is used regardless of environment
    monkeypatch.setenv("LM_PROVIDER", "local-echo")
    bus = EventBus()

    # Future that will be set when llm.result is published
    loop = asyncio.get_event_loop()
    fut = loop.create_future()

    async def on_result(message: Message):
        if message.type == "llm.result" and not fut.done():
            fut.set_result(message.payload.get("output"))

    bus.subscribe(["llm.result"], on_result)

    modules = discover_and_register_modules(bus)
    assert modules, "No modules were discovered"

    await bus.publish(
        Message(
            type="llm.generate",
            channel=Channel.API,
            payload={"prompt": "Ping"},
            correlation_id="test-llm",
        )
    )

    output = await asyncio.wait_for(fut, timeout=2.0)
    assert "local-echo" in output
