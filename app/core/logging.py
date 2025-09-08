"""Structured logging utilities for the modular backend."""

from __future__ import annotations

import logging
import json
from contextvars import ContextVar
from typing import Optional


# Context variable to store the current correlation ID.
_correlation_id: ContextVar[Optional[str]] = ContextVar("correlation_id", default=None)


class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        record.correlation_id = _correlation_id.get()
        log_dict = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "name": record.name,
            "message": record.getMessage(),
            "correlation_id": getattr(record, "correlation_id", None),
        }
        reserved_keys = {
            "name",
            "levelno",
            "levelname",
            "pathname",
            "filename",
            "module",
            "exc_info",
            "exc_text",
            "lineno",
            "funcName",
            "created",
            "msecs",
            "relativeCreated",
            "thread",
            "threadName",
            "processName",
            "process",
            "message",
            "args",
            "msg",
            "correlation_id",
        }
        for key, value in record.__dict__.items():
            if key.startswith("_") or key in reserved_keys:
                continue
            try:
                json.dumps(value)
            except (TypeError, ValueError):
                continue
            log_dict[key] = value
        return json.dumps(log_dict)


def setup_logging(level: str = "INFO") -> None:
    root_logger = logging.getLogger()
    # if handlers already configured, skip
    if any(isinstance(h, logging.Handler) for h in root_logger.handlers):
        return
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())
    root_logger.addHandler(handler)
    root_logger.setLevel(level)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def bind_correlation_id(correlation_id: Optional[str]) -> None:
    _correlation_id.set(correlation_id)
