from collections import defaultdict
from typing import Awaitable, Callable, DefaultDict, Iterable, List

from app.core.events import Message

Handler = Callable[[Message], Awaitable[None]]


class Registry:
    def __init__(self) -> None:
        self._handlers: DefaultDict[str, List[Handler]] = defaultdict(list)

    def subscribe(self, event_types: Iterable[str], handler: Handler) -> None:
        for event_type in event_types:
            if handler not in self._handlers[event_type]:
                self._handlers[event_type].append(handler)

    def get_handlers(self, event_type: str) -> List[Handler]:
        return list(self._handlers.get(event_type, []))
