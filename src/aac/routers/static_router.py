"""Static Router baseline (TV3 — Phase 4).

Selects Rule, ML, or LLM via fixed observable rules (e.g., route to Rule when
the parser extracts all required slots). Never uses hidden difficulty labels.
"""

from __future__ import annotations

from aac.contracts.task import TaskInput
from aac.engines.rule.parser import RuleParser
from aac.routers.base import BaseRouter, RoutingDecision


class StaticRouter(BaseRouter):
    """Rule-based router using only observable task/parser signals."""

    name = "static-router"

    def __init__(self, parser: RuleParser | None = None) -> None:
        self.parser = parser or RuleParser()

    def route(self, task: TaskInput) -> RoutingDecision:
        raise NotImplementedError  # TODO(Phase4/TV3)

