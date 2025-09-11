"""HTTP/REST API Connector for making external API calls."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, Optional

import aiohttp
from aiohttp import ClientTimeout

from app.core.bus import EventBus
from app.core.events import Channel, Message
from app.core.logging import get_logger


class HttpApiConnector:
    """Connector for making HTTP API requests."""

    def __init__(self, bus: EventBus) -> None:
        self.bus = bus
        self.session: Optional[aiohttp.ClientSession] = None
        self._logger = get_logger(self.__class__.__name__)

    async def start(self) -> None:
        """Initialize the HTTP client session."""
        timeout = ClientTimeout(total=30)
        self.session = aiohttp.ClientSession(timeout=timeout)
        self._logger.info("HTTP API connector started")

    async def stop(self) -> None:
        """Close the HTTP client session."""
        if self.session:
            await self.session.close()
            self._logger.info("HTTP API connector stopped")

    async def make_request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Make an HTTP request."""
        if not self.session:
            raise RuntimeError("HTTP connector not started")

        try:
            async with self.session.request(
                method=method,
                url=url,
                headers=headers,
                data=data,
                json=json_data,
            ) as response:
                result = {
                    "status": response.status,
                    "headers": dict(response.headers),
                    "url": str(response.url),
                }

                if response.content_type == "application/json":
                    result["json"] = await response.json()
                else:
                    result["text"] = await response.text()

                self._logger.info(
                    "HTTP request completed",
                    extra={
                        "method": method,
                        "url": url,
                        "status": response.status,
                    },
                )
                return result

        except Exception as exc:
            self._logger.error(
                "HTTP request failed",
                extra={"method": method, "url": url, "error": str(exc)},
            )
            raise

    async def get(self, url: str, headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """Make a GET request."""
        return await self.make_request("GET", url, headers=headers)

    async def post(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Make a POST request."""
        return await self.make_request("POST", url, headers=headers, data=data, json_data=json_data)

    async def put(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Make a PUT request."""
        return await self.make_request("PUT", url, headers=headers, data=data, json_data=json_data)

    async def delete(self, url: str, headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """Make a DELETE request."""
        return await self.make_request("DELETE", url, headers=headers)
