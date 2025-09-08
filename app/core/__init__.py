"""Core package exporting key primitives for the modular backend."""
from .config import Settings
from .events import Message, Channel
from .bus import EventBus
from .registry import Registry
from .logging import setup_logging, get_logger, bind_correlation_id
from .loader import discover_and_register_modules
from .connections import connection_manager
__all__ = [
	"Settings",
	"Message",
	"Channel",
	"EventBus",
	"Registry",
	"setup_logging",
	"get_logger",
	"bind_correlation_id",
	"discover_and_register_modules",
	"connection_manager",
]

"""Core package exporting key primitives for the modular backend."""

from .config import Settings
from .events import Message, Channel
from .bus import EventBus
from .registry import Registry
from .logging import setup_logging, get_logger, bind_correlation_id
from .loader import discover_and_register_modules
from .connections import connection_manager

__all__ = [
	"Settings",
	"Message",
	"Channel",
	"EventBus",
	"Registry",
	"setup_logging",
	"get_logger",
	"bind_correlation_id",
	"discover_and_register_modules",
	"connection_manager",
]
