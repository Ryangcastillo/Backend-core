from __future__ import annotations

import importlib
import inspect
import pkgutil
from typing import List

from app.core.bus import EventBus
from app.core.logging import get_logger
from app.modules.base import BaseModule


def discover_and_register_modules(bus: EventBus, package: str = "app.modules") -> List[BaseModule]:
    logger = get_logger(__name__)
    loaded_modules: List[BaseModule] = []

    pkg = importlib.import_module(package)
    for finder, name, ispkg in pkgutil.walk_packages(pkg.__path__, pkg.__name__ + "."):
        if not ispkg and name.endswith(".module"):
            try:
                module = importlib.import_module(name)
            except Exception as exc:
                logger.error("Failed to import module", extra={"module_name": name, "error_message": str(exc)})
                continue
            for _, cls in inspect.getmembers(module, inspect.isclass):
                if issubclass(cls, BaseModule) and cls is not BaseModule:
                    try:
                        instance: BaseModule = cls(bus)
                        bus.subscribe(instance.handles(), instance.handle)
                        loaded_modules.append(instance)
                        logger.info(
                            "Registered module",
                            extra={
                                "module_name": cls.__name__,
                                "events": list(instance.handles()),
                            },
                        )
                    except Exception as exc:
                        logger.error(
                            "Failed to instantiate module",
                            extra={
                                "module_name": cls.__name__,
                                "error_message": str(exc),
                            },
                        )
    return loaded_modules
