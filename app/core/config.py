"""Application configuration management."""

from dataclasses import dataclass
import os
from typing import Optional


@dataclass(frozen=True)
class Settings:
    env: str = "development"
    debug: bool = False
    log_level: str = "INFO"
    message_timeout: float = 30.0
    metrics_enabled: bool = True
    retention_days: int = 365

    @classmethod
    def from_env(cls) -> "Settings":
        env = os.getenv("ENV", cls.env)
        debug_str = os.getenv("DEBUG", str(cls.debug))
        debug = debug_str.lower() in {"1", "true", "yes", "on"}
        log_level = os.getenv("LOG_LEVEL", cls.log_level)
        timeout_str = os.getenv("MESSAGE_TIMEOUT", str(cls.message_timeout))
        try:
            message_timeout = float(timeout_str)
        except ValueError:
            message_timeout = cls.message_timeout
        metrics_str = os.getenv("METRICS_ENABLED", str(cls.metrics_enabled))
        metrics_enabled = metrics_str.lower() in {"1", "true", "yes", "on"}
        retention_str = os.getenv("RETENTION_DAYS", str(cls.retention_days))
        try:
            retention_days = int(retention_str)
        except ValueError:
            retention_days = cls.retention_days
        return cls(
            env=env,
            debug=debug,
            log_level=log_level.upper(),
            message_timeout=message_timeout,
            metrics_enabled=metrics_enabled,
            retention_days=retention_days,
        )
