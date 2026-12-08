"""Rule-based Engine supporting Track A and Track B via FSM and condition logic (TV3)."""

from __future__ import annotations

from aac.contracts.engine import EngineResponse
from aac.contracts.task import TaskInput
from aac.engines.base import BaseEngine
from aac.engines.rule.parser import RuleParser
from aac.env.api import ToolAPI


class RuleEngine(BaseEngine):
    """Non-ML, non-LLM baseline engine using Regex/FSM/conditions through TV5 ToolAPI."""

    name = "rule-based"

    def __init__(self, parser: RuleParser | None = None) -> None:
        self.parser = parser or RuleParser()

    def run(self, task: TaskInput, api: ToolAPI, timeout_s: float = 30.0) -> EngineResponse:
        raise NotImplementedError  # TODO(Phase2/TV3)

