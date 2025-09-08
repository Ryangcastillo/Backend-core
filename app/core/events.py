from __future__ import annotations

import uuid
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional


class Channel(str, Enum):
    API = "api"
    MODULE = "module"
    CONNECTOR = "connector"


@dataclass(frozen=True)
class Message:
    type: str
    channel: Channel
    payload: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    correlation_id: Optional[str] = None

    def with_correlation(self, correlation_id: str) -> "Message":
        new_metadata = dict(self.metadata)
        new_metadata["correlation_id"] = correlation_id
        return replace(self, metadata=new_metadata, correlation_id=correlation_id)
