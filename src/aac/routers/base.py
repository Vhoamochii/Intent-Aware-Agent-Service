"""Router interface and Always-LLM reference baseline (TV1)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from aac.contracts.task import TaskInput


@dataclass(frozen=True)
class RoutingDecision:
    """Engine selected prior to execution, or safe fallback (clarify / stop)."""

    target_engine: str | None  # "rule-based" | "ml-engine" | "llm-agent" | None (fallback)
    fallback_action: str | None = None  # None | "clarify" | "stop"
    confidence: float = 1.0
    reason: str | None = None


class BaseRouter(ABC):
    """Selects an engine before execution using only observable task features."""

    name: str = "base-router"

    @abstractmethod
    def route(self, task: TaskInput) -> RoutingDecision:
        """Choose which engine should handle `task` without inspecting hidden labels."""


class AlwaysLLMRouter(BaseRouter):
    """Reference baseline routing every task to TV4 LLM Agent."""

    name = "always-llm"

    def route(self, task: TaskInput) -> RoutingDecision:
        return RoutingDecision(target_engine="llm-agent", confidence=1.0, reason="always-llm baseline")

