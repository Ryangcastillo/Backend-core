from __future__ import annotations

import os
from typing import Any, Dict, Iterable, Optional

from app.connectors.base import BaseConnector
from app.core.bus import EventBus
from app.core.connections import ConnectionInfo, connection_manager
from app.core.events import Message
from app.core.logging import get_logger


class LanguageModelConnector(BaseConnector):
    def __init__(
        self,
        bus: EventBus,
        *,
        provider: str,
        credentials_env: str,
        base_url: Optional[str] = None,
        extra_config: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(bus)
        self.provider = provider
        self.credentials_env = credentials_env
        self.api_key = os.getenv(credentials_env)
        self.base_url = base_url
        self.extra_config = extra_config or {}
        self._logger = get_logger(self.__class__.__name__)

        connection_manager.register(
            key=f"lm_{provider.lower()}",
            info=ConnectionInfo(
                name=f"{provider} Language Model",
                type="language_model",
                provider=provider,
                credentials_env=credentials_env,
                config={"base_url": base_url, **self.extra_config},
            ),
        )
        if not self.api_key:
            self._logger.warning(
                "No API key found for language model provider",
                extra={"provider": provider},
            )

    def start(self) -> None:
        return

    def handles(self) -> Iterable[str]:
        return []

    async def handle(self, message: Message) -> None:
        raise NotImplementedError

    async def call_model(self, prompt: str, **params: Any) -> str:
        raise NotImplementedError
