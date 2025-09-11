from __future__ import annotations

import os
from typing import Iterable

from app.core.bus import EventBus
from app.core.events import Channel, Message
from app.core.logging import get_logger
from app.modules.base import BaseModule
from app.connectors.language_model_connector import LanguageModelConnector, LanguageModelConfig
from app.core.prompts import PromptResolver


class LLMModule(BaseModule):
    """Module that handles `llm.generate` events and emits `llm.result`.

    Provider selection is environment-driven via `LM_PROVIDER`, `LM_CREDENTIALS_ENV`,
    `LM_BASE_URL`, and `LM_MODEL`. Defaults to a safe offline local-echo provider
    when no credentials are present or provider is set to `local-echo`.
    """

    def __init__(self, bus: EventBus) -> None:
        super().__init__(bus)
        self._logger = get_logger(self.__class__.__name__)
        cfg = LanguageModelConfig.from_env()
        self._connector = LanguageModelConnector(
            bus,
            provider=cfg.provider,
            credentials_env=cfg.credentials_env,
            base_url=cfg.base_url,
            model=cfg.model,
            extra_config=cfg.extra or {},
        )
        self._prompts = PromptResolver()

    def handles(self) -> Iterable[str]:
        return ("llm.generate",)

    async def handle(self, message: Message) -> None:
        if message.type != "llm.generate":
            return
        payload = message.payload or {}
        prompt = payload.get("prompt")
        params = payload.get("params", {})
        if not prompt:
            template_id = payload.get("template")
            variables = payload.get("vars", {})
            prompt = self._prompts.resolve(template_id=template_id, variables=variables)
        if not prompt:
            await self._emit_error(message, reason="missing prompt")
            return
        try:
            output = await self._connector.call_model(prompt, **params)
            await self.bus.publish(
                Message(
                    type="llm.result",
                    channel=Channel.MODULE,
                    payload={
                        "output": output,
                        "provider": self._connector.provider_name,
                        "model": params.get("model") or self._connector.model or "",
                    },
                    correlation_id=message.correlation_id or message.id,
                )
            )
        except Exception as exc:
            self._logger.error("LLM generation failed", extra={"error_message": str(exc)})
            await self._emit_error(message, reason=str(exc))

    async def _emit_error(self, message: Message, *, reason: str) -> None:
        await self.bus.publish(
            Message(
                type="llm.error",
                channel=Channel.MODULE,
                payload={"reason": reason},
                correlation_id=message.correlation_id or message.id,
            )
        )
