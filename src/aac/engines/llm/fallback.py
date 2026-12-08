"""Fallback signaling for Phase 4 integration between TV4 LLM Agent and TV1 Adaptive Router."""

from __future__ import annotations

from dataclasses import dataclass

from aac.contracts.engine import EngineResponse


@dataclass(frozen=True)
class FallbackSignal:
    """Structured signal telling TV1 Router/Runner whether to clarify or safely stop."""

    should_fallback: bool
    recommended_action: str  # none | clarify | safe_stop
    reason: str | None = None
    error_category: str | None = None


def build_fallback_signal(response: EngineResponse) -> FallbackSignal:
    """Inspect an LLM Agent EngineResponse (timeouts, validator blocks, parse failures) for Phase 4 fallback."""
    raise NotImplementedError  # TODO(Phase4/TV4-TV1)

