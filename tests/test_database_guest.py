import asyncio
import os
import sys

import pytest

# Ensure the repository root is on sys.path so `import app` works when running pytest.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from sqlalchemy import select

from app.core import EventBus, discover_and_register_modules
from app.core.events import Channel, Message
from app.core.models import Guest, get_database_manager, init_database


@pytest.mark.asyncio
async def test_guest_saved_to_database():
    # Initialize database for test
    database_url = "sqlite+aiosqlite:///./test_backend.db"
    db_manager = init_database(database_url)
    await db_manager.init_db()

    try:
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
        print(f"Loaded modules: {[m.__class__.__name__ for m in modules]}")  # Debug output
        
        # Publish guest.created event
        guest_id = "test-guest-456"
        print(f"Publishing guest.created event for {guest_id}")
        await bus.publish(
            Message(
                type="guest.created",
                channel=Channel.API,
                payload={
                    "guest_id": guest_id,
                    "first_name": "Test",
                    "last_name": "User"
                },
                correlation_id="test-db-cor",
            )
        )
        print("Event published, waiting for processing...")

        # Wait for processing
        result = await asyncio.wait_for(fut, timeout=2.0)
        assert result == guest_id

        # Verify guest was saved to database
        session = await db_manager.get_session()
        async with session:
            result = await session.execute(select(Guest).where(Guest.guest_id == guest_id))
            guest = result.scalar_one_or_none()
            assert guest is not None
            assert guest.guest_id == guest_id
            assert guest.first_name == "Test"
            assert guest.last_name == "User"
            assert guest.processed_at is None  # Not set in current implementation

    finally:
        # Clean up test database
        if os.path.exists("./test_backend.db"):
            os.remove("./test_backend.db")
