from __future__ import annotations

import os
from typing import Dict, Iterable

from app.core.bus import EventBus
from app.core.events import Message
from app.core.logging import get_logger
from app.modules.base import BaseModule


class AgentTaskManager(BaseModule):
    """A minimal, safe agent task manager that listens for agent.* events.

    Behavior:
    - handles 'agent.describe_rules' -> publishes 'agent.rules' with a short summary
    - handles 'agent.execute_task' -> validates task against a small allow-list and responds with 'agent.task_result'

    This module performs no network calls and requires explicit human approval to extend.
    """

    def __init__(self, bus: EventBus) -> None:
        super().__init__(bus)
        self._logger = get_logger(self.__class__.__name__)
        # small allow-list for actions an agent may perform without interactive approval
        # extended with a safe LLM orchestration path (event-driven, no direct network calls here)
        self._allow_list = {"noop", "log", "llm_generate"}
        # pending map: correlation_id -> task_id for llm orchestration
        self._pending: Dict[str, str] = {}
        # load rules summary from repo if present
        try:
            rules_path = os.path.join(
                os.path.dirname(__file__), "..", "..", "agent_rules.md"
            )
            rules_path = os.path.abspath(rules_path)
            if os.path.exists(rules_path):
                with open(rules_path, "r", encoding="utf-8") as fh:
                    self._rules_summary = fh.read()
            else:
                self._rules_summary = "(no rules file found)"
        except Exception:
            self._rules_summary = "(error loading rules)"

    def handles(self) -> Iterable[str]:
        return ("agent.describe_rules", "agent.execute_task", "llm.result", "llm.error")

    async def handle(self, message: Message) -> None:
        t = message.type
        if t == "agent.describe_rules":
            await self._handle_describe_rules(message)
        elif t == "agent.execute_task":
            await self._handle_execute_task(message)
        elif t in ("llm.result", "llm.error"):
            await self._handle_llm_feedback(message)
        else:
            self._logger.debug("Unhandled agent message", extra={"type": t})

    async def _handle_describe_rules(self, message: Message) -> None:
        # publish a message containing a short summary of the rules
        payload = {"summary": self._rules_summary[:4000]}
        resp = Message(
            type="agent.rules",
            channel=message.channel,
            payload=payload,
            correlation_id=message.correlation_id or message.id,
        )
        await self.bus.publish(resp)

    async def _handle_execute_task(self, message: Message) -> None:
        task = message.payload.get("task", {})
        action = task.get("action")
        task_id = task.get("id", "unknown")

        result = {"task_id": task_id}

        if action not in self._allow_list:
            result.update({"status": "rejected", "reason": "action not allowed without manual approval"})
            self._logger.warning("Agent task rejected", extra={"task": task})
        else:
            # perform simple allowed actions
            if action == "noop":
                result.update({"status": "ok", "output": None})
            elif action == "log":
                msg = task.get("message", "")
                self._logger.info("Agent requested log", extra={"message": msg})
                result.update({"status": "ok", "output": msg})
            elif action == "llm_generate":
                prompt = task.get("prompt")
                params = task.get("params", {})
                if not prompt:
                    result.update({"status": "rejected", "reason": "missing prompt"})
                else:
                    # issue llm.generate event and mark task as pending
                    corr = message.correlation_id or message.id
                    self._pending[corr] = task_id
                    await self.bus.publish(
                        Message(
                            type="llm.generate",
                            channel=message.channel,
                            payload={"prompt": prompt, "params": params},
                            correlation_id=corr,
                        )
                    )
                    result.update({"status": "pending"})
            else:
                result.update({"status": "unknown_action"})

        resp = Message(
            type="agent.task_result",
            channel=message.channel,
            payload=result,
            correlation_id=message.correlation_id or message.id,
        )
        await self.bus.publish(resp)

    async def _handle_llm_feedback(self, message: Message) -> None:
        corr = message.correlation_id or message.id
        task_id = self._pending.pop(corr, None)
        if not task_id:
            # no waiting task; ignore but log
            self._logger.debug("LLM feedback with no pending task", extra={"correlation_id": corr})
            return
        if message.type == "llm.result":
            payload = {"task_id": task_id, "status": "ok", "output": message.payload.get("output")}
        else:
            payload = {"task_id": task_id, "status": "error", "reason": message.payload.get("reason", "unknown")}
        await self.bus.publish(
            Message(
                type="agent.task_result",
                channel=message.channel,
                payload=payload,
                correlation_id=corr,
            )
        )
