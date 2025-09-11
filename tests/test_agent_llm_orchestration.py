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
async def test_agent_llm_generate_local_echo(monkeypatch):
    # Force local echo to avoid any network usage
    monkeypatch.setenv("LM_PROVIDER", "local-echo")

    bus = EventBus()

    loop = asyncio.get_event_loop()
    fut = loop.create_future()

    async def on_task_result(message: Message):
        # The module first emits a pending result, then a final ok; we wait for ok
        if message.type == "agent.task_result" and message.payload.get("status") == "ok" and not fut.done():
            fut.set_result(message.payload.get("output"))

    bus.subscribe(["agent.task_result"], on_task_result)

    modules = discover_and_register_modules(bus)
    assert modules, "No modules were discovered"

    # Kick off an agent task to generate text via LLM
    await bus.publish(
        Message(
            type="agent.execute_task",
            channel=Channel.API,
            payload={
                "task": {
                    "id": "t-llm-1",
                    "action": "llm_generate",
                    "prompt": "Ping",
                }
            },
            correlation_id="test-agent-llm",
        )
    )

    output = await asyncio.wait_for(fut, timeout=2.0)
    assert isinstance(output, str)
    assert "local-echo" in output

