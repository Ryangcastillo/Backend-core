from __future__ import annotations

import asyncio
import json
import os
from dataclasses import dataclass
from typing import Any, Dict, Iterable, Optional

from app.connectors.base import BaseConnector
from app.core.bus import EventBus
from app.core.connections import ConnectionInfo, connection_manager
from app.core.events import Message
from app.core.logging import get_logger


class _BaseLMProvider:
    async def generate(self, prompt: str, **params: Any) -> str:  # pragma: no cover - interface
        raise NotImplementedError


class _LocalEchoProvider(_BaseLMProvider):
    async def generate(self, prompt: str, **params: Any) -> str:
        model = params.get("model", "local-echo")
        prefix = params.get("prefix", "")
        suffix = params.get("suffix", "")
        # Deterministic local response; safe, offline
        content = prompt.strip().replace("\n", " ")
        snippet = content[:200]
        return f"{prefix}[local-echo model={model}] {snippet}{suffix}"


class _OpenAIProvider(_BaseLMProvider):
    def __init__(self, api_key: str, base_url: Optional[str] = None, model: Optional[str] = None) -> None:
        self.api_key = api_key
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")
        self.model = model or "gpt-4o-mini"

    async def generate(self, prompt: str, **params: Any) -> str:
        # Minimal HTTP client using stdlib only; executed in a thread to avoid blocking loop.
        def _request() -> str:
            import urllib.request
            import urllib.error

            url = f"{self.base_url}/chat/completions"
            body = {
                "model": params.get("model", self.model),
                "messages": [{"role": "user", "content": prompt}],
                "temperature": params.get("temperature", 0.2),
                "max_tokens": params.get("max_tokens", 256),
            }
            data = json.dumps(body).encode("utf-8")
            req = urllib.request.Request(url, data=data, headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            })
            try:
                with urllib.request.urlopen(req, timeout=float(params.get("timeout", 20))) as resp:  # nosec B310
                    raw = resp.read().decode("utf-8")
                    obj = json.loads(raw)
                    return obj["choices"][0]["message"]["content"].strip()
            except (urllib.error.HTTPError, urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError) as e:
                # Let caller handle the error details; return a succinct message
                raise RuntimeError(f"LM request failed: {e}")

        # Guard: if network is not available, this will raise quickly; caller decides fallback.
        return await asyncio.to_thread(_request)


class _OpenRouterProvider(_BaseLMProvider):
    def __init__(self, api_key: str, base_url: Optional[str] = None, model: Optional[str] = None) -> None:
        self.api_key = api_key
        self.base_url = (base_url or "https://openrouter.ai/api/v1").rstrip("/")
        self.model = model or "openrouter/auto"

    async def generate(self, prompt: str, **params: Any) -> str:
        def _request() -> str:
            import urllib.request
            import urllib.error

            url = f"{self.base_url}/chat/completions"
            body = {
                "model": params.get("model", self.model),
                "messages": [{"role": "user", "content": prompt}],
                "temperature": params.get("temperature", 0.2),
                "max_tokens": params.get("max_tokens", 256),
            }
            data = json.dumps(body).encode("utf-8")
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            # Optional OpenRouter headers for attribution; safe to omit
            referer = os.getenv("OPENROUTER_REFERER")
            title = os.getenv("OPENROUTER_TITLE")
            if referer:
                headers["HTTP-Referer"] = referer
            if title:
                headers["X-Title"] = title
            req = urllib.request.Request(url, data=data, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=float(params.get("timeout", 20))) as resp:  # nosec B310
                    raw = resp.read().decode("utf-8")
                    obj = json.loads(raw)
                    return obj["choices"][0]["message"]["content"].strip()
            except (urllib.error.HTTPError, urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError) as e:
                raise RuntimeError(f"LM request failed: {e}")

        return await asyncio.to_thread(_request)


@dataclass
class LanguageModelConfig:
    provider: str
    credentials_env: str
    base_url: Optional[str] = None
    model: Optional[str] = None
    extra: Dict[str, Any] = None  # type: ignore[assignment]

    @classmethod
    def from_env(cls) -> "LanguageModelConfig":
        # Start with raw env
        provider = os.getenv("LM_PROVIDER")
        credentials_env = os.getenv("LM_CREDENTIALS_ENV") or "LM_API_KEY"
        base_url = os.getenv("LM_BASE_URL")
        model = os.getenv("LM_MODEL")

        # Apply profile defaults if provided and any fields missing
        profile = (os.getenv("LM_PROFILE") or "").strip()

        def _norm(s: str) -> str:
            return s.lower().replace("_", "-")

        if profile:
            pname = _norm(profile)
            # Known profiles
            profiles = {
                # Maps to OpenRouter + gpt-oss-120b defaults
                "openaios": {
                    "provider": "openrouter",
                    "credentials_env": "OPENROUTER_API_KEY",
                    "base_url": "https://openrouter.ai/api/v1",
                    "model": "gpt-oss-120b",
                },
                # Allow the literal phrase mentioned by user
                "backend-env-switches-opena ios": {
                    "provider": "openrouter",
                    "credentials_env": "OPENROUTER_API_KEY",
                    "base_url": "https://openrouter.ai/api/v1",
                    "model": "gpt-oss-120b",
                },
            }
            # normalize key: collapse spaces
            key = pname.replace(" ", "")
            # also try raw pname for safety
            p = profiles.get(key) or profiles.get(pname)
            if p:
                provider = provider or p.get("provider")
                credentials_env = credentials_env or p.get("credentials_env", credentials_env)
                base_url = base_url or p.get("base_url")
                model = model or p.get("model")

        return cls(
            provider=provider or "local-echo",
            credentials_env=credentials_env,
            base_url=base_url,
            model=model,
            extra={},
        )


class LanguageModelConnector(BaseConnector):
    """Swappable language model connector.

    Selects a provider based on configuration and exposes `call_model()`
    for modules to invoke text generation via events.
    """

    def __init__(
        self,
        bus: EventBus,
        *,
        provider: str,
        credentials_env: str,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        extra_config: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(bus)
        self.provider_name = provider
        self.credentials_env = credentials_env
        self.api_key = os.getenv(credentials_env)
        self.base_url = base_url
        self.model = model
        self.extra_config = extra_config or {}
        self._logger = get_logger(self.__class__.__name__)

        # Register connection metadata (no secrets stored)
        connection_manager.register(
            key=f"lm_{provider.lower()}",
            info=ConnectionInfo(
                name=f"{provider} Language Model",
                type="language_model",
                provider=provider,
                credentials_env=credentials_env,
                config={"base_url": base_url, "model": model, **self.extra_config},
            ),
        )

        # Instantiate provider
        self._provider: _BaseLMProvider
        pname = provider.lower()
        if pname in {"openai", "oai"}:
            if not self.api_key:
                self._logger.warning(
                    "No API key found for provider; falling back to local-echo",
                    extra={"provider": provider},
                )
                self._provider = _LocalEchoProvider()
            else:
                self._provider = _OpenAIProvider(self.api_key, base_url=self.base_url, model=self.model)
        elif pname in {"openrouter", "or"}:
            if not self.api_key:
                self._logger.warning(
                    "No API key found for provider; falling back to local-echo",
                    extra={"provider": provider},
                )
                self._provider = _LocalEchoProvider()
            else:
                self._provider = _OpenRouterProvider(self.api_key, base_url=self.base_url, model=self.model)
        else:
            self._provider = _LocalEchoProvider()

    # Connectors are not auto-discovered; modules call into this.
    def start(self) -> None:
        return

    def handles(self) -> Iterable[str]:
        return []

    async def handle(self, message: Message) -> None:  # pragma: no cover - connectors typically not direct handlers
        raise NotImplementedError

    async def call_model(self, prompt: str, **params: Any) -> str:
        return await self._provider.generate(prompt, **params)
