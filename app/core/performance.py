from __future__ import annotations

import functools
import time
import asyncio
from typing import Any, Callable, TypeVar

from app.core.logging import get_logger

F = TypeVar("F", bound=Callable[..., Any])


def monitor_performance(func: F) -> F:
    logger = get_logger(func.__module__)

    @functools.wraps(func)
    async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()
        try:
            result = await func(*args, **kwargs)  # type: ignore[misc]
            return result
        finally:
            duration = (time.perf_counter() - start_time) * 1000
            logger.info("Function executed", extra={"function": func.__qualname__, "duration_ms": round(duration, 2)})

    @functools.wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            duration = (time.perf_counter() - start_time) * 1000
            logger.info("Function executed", extra={"function": func.__qualname__, "duration_ms": round(duration, 2)})

    if asyncio.iscoroutinefunction(func):
        return async_wrapper  # type: ignore[return-value]
    else:
        return sync_wrapper  # type: ignore[return-value]
