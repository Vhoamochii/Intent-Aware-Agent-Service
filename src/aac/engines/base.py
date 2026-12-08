"""Shared interface implemented by Rule Engine (TV3), ML Engine (TV1), and LLM Agent (TV4)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from aac.contracts.engine import EngineResponse
from aac.contracts.task import TaskInput
from aac.env.api import ToolAPI


class BaseEngine(ABC):
    """Common contract so all three engines run identically through TV5 Runner."""

    name: str = "base-engine"

    @abstractmethod
    def run(self, task: TaskInput, api: ToolAPI, timeout_s: float = 30.0) -> EngineResponse:
        """Solve `task` (Track A or Track B) strictly through TV5 `api` within `timeout_s`."""

