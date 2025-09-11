from __future__ import annotations

import asyncio
import os
from typing import Any, Dict, Optional

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel, Field

from app.core import Channel, EventBus, Message, discover_and_register_modules, get_logger, setup_logging, Settings


class EventIn(BaseModel):
    payload: Dict[str, Any] = Field(default_factory=dict)
    correlation_id: Optional[str] = None
    channel: Optional[str] = None


security = HTTPBasic(auto_error=False)


def _auth_dependency(credentials: Optional[HTTPBasicCredentials] = Depends(security)) -> None:
    scheme = os.getenv("HTTP_AUTH_SCHEME", "none").lower()
    if scheme == "none":
        return
    if scheme == "basic":
        user = os.getenv("HTTP_BASIC_USER")
        pw = os.getenv("HTTP_BASIC_PASS")
        if not credentials or credentials.username != (user or "") or credentials.password != (pw or ""):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        return
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported auth scheme")


def get_app() -> FastAPI:
    settings = Settings.from_env()
    setup_logging(level=settings.log_level)
    logger = get_logger("http")

    app = FastAPI(title="Modular Backend HTTP Gateway")

    bus = EventBus(instrumentation=settings.metrics_enabled)
    modules = discover_and_register_modules(bus)
    logger.info("HTTP gateway started", extra={"modules": [m.__class__.__name__ for m in modules]})

    app.state.bus = bus
    app.state.logger = logger

    @app.get("/healthz")
    async def health() -> Dict[str, Any]:
        return {"status": "ok", "modules": [m.__class__.__name__ for m in modules]}

    @app.post("/events/{event_type}")
    async def publish_event(event_type: str, body: EventIn, req: Request, _: None = Depends(_auth_dependency)) -> Dict[str, Any]:
        wait_for = req.query_params.get("wait_for")  # optional event type to await
        timeout = float(req.query_params.get("timeout", os.getenv("EVENT_WAIT_TIMEOUT", 5.0)))

        try:
            channel = Channel(body.channel) if body.channel else Channel.API
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid channel")

        message = Message(
            type=event_type,
            channel=channel,
            payload=body.payload,
            correlation_id=body.correlation_id,
        )

        # if no wait_for, fire-and-forget
        if not wait_for:
            await app.state.bus.publish(message)
            return {"status": "accepted", "correlation_id": message.correlation_id or message.id}

        # await first matched event with same correlation_id
        loop = asyncio.get_event_loop()
        fut: asyncio.Future[Message] = loop.create_future()

        async def on_msg(m: Message) -> None:
            if m.type == wait_for and (m.correlation_id == (message.correlation_id or message.id)) and not fut.done():
                fut.set_result(m)

        app.state.bus.subscribe([wait_for], on_msg)
        await app.state.bus.publish(message)
        try:
            out = await asyncio.wait_for(fut, timeout=timeout)
            return {
                "status": "ok",
                "correlation_id": out.correlation_id,
                "type": out.type,
                "payload": out.payload,
            }
        except asyncio.TimeoutError:
            raise HTTPException(status_code=504, detail="Timed out waiting for event")

    return app

