from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class ConnectionInfo:
    name: str
    type: str
    provider: str
    credentials_env: str
    config: Dict[str, Any] = field(default_factory=dict)


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: Dict[str, ConnectionInfo] = {}

    def register(self, key: str, info: ConnectionInfo) -> None:
        self._connections[key] = info

    def get(self, key: str) -> Optional[ConnectionInfo]:
        return self._connections.get(key)

    def all(self) -> Dict[str, ConnectionInfo]:
        return dict(self._connections)


# singleton
connection_manager = ConnectionManager()
