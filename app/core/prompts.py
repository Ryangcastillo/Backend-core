from __future__ import annotations

import os
from dataclasses import dataclass
from string import Template
from typing import Any, Dict, Optional

from app.core.logging import get_logger


@dataclass
class PromptConfig:
    prompts_dir: Optional[str] = None

    @classmethod
    def from_env(cls) -> "PromptConfig":
        return cls(prompts_dir=os.getenv("PROMPTS_DIR"))


class PromptResolver:
    """Resolve prompts from either direct text, environment, or files.

    Resolution order:
    1) explicit `prompt` argument
    2) env var `PROMPT_<UPPER_ID>`
    3) file `<prompts_dir>/<id>.txt` or `.md`
    """

    def __init__(self, cfg: Optional[PromptConfig] = None) -> None:
        self.cfg = cfg or PromptConfig.from_env()
        self._logger = get_logger(self.__class__.__name__)

    def resolve(self, *, template_id: Optional[str] = None, prompt: Optional[str] = None, variables: Optional[Dict[str, Any]] = None) -> Optional[str]:
        if prompt:
            return self._render(prompt, variables)
        if not template_id:
            return None
        # 1) env var
        env_key = f"PROMPT_{template_id.upper()}"
        env_val = os.getenv(env_key)
        if env_val:
            return self._render(env_val, variables)
        # 2) file in prompts_dir
        base = (self.cfg.prompts_dir or "").strip()
        if base:
            for ext in (".txt", ".md"):
                path = os.path.join(base, f"{template_id}{ext}")
                if os.path.exists(path):
                    try:
                        with open(path, "r", encoding="utf-8") as fh:
                            content = fh.read()
                            return self._render(content, variables)
                    except Exception as exc:
                        self._logger.error("Failed reading prompt file", extra={"path": path, "error_message": str(exc)})
        return None

    def _render(self, text: str, variables: Optional[Dict[str, Any]]) -> str:
        variables = variables or {}
        try:
            return Template(text).safe_substitute(**variables)
        except Exception:
            # Fallback: best-effort formatting
            return text

