"""TV4 LLM Agent Engine: bounded tool-calling loop with timeout, retry, and safe stop.

Invariants from ĐATH-Kế-hoạch-và-chia-việc.pdf (§8 TV4):
1. Runs both Track A and Track B through the shared BaseEngine interface.
2. Never bypasses TV5 Validator; every device interaction goes via `api`.
3. Never fabricates missing (`null`) context fields; clarifies or stops safely.
4. Enforces `max_turns` and overall `timeout_s`; retries tool timeout only within budget.
5. Logs full trace, token counts, retries, parse errors, and error categories
   (intent | plan | missing_device | blocked | timeout | json).
"""

from __future__ import annotations

from aac.contracts.engine import EngineResponse
from aac.contracts.task import TaskInput
from aac.engines.base import BaseEngine
from aac.engines.llm.config import LLMConfig
from aac.engines.llm.json_parser import StrictJSONParser
from aac.engines.llm.model_adapter import BaseModelAdapter
from aac.engines.llm.prompts import PromptBuilder
from aac.env.api import ToolAPI


class LLMAgentEngine(BaseEngine):
    """Tool-calling LLM agent backed by a local 1-4B quantized Instruct model."""

    name = "llm-agent"

    def __init__(
        self,
        adapter: BaseModelAdapter,
        config: LLMConfig | None = None,
        prompt_builder: PromptBuilder | None = None,
        parser: StrictJSONParser | None = None,
    ) -> None:
        self.adapter = adapter
        self.config = config or adapter.config
        self.prompt_builder = prompt_builder or PromptBuilder()
        self.parser = parser or StrictJSONParser()

    def run(self, task: TaskInput, api: ToolAPI, timeout_s: float = 30.0) -> EngineResponse:
        """Execute the bounded prompt -> parse -> TV5 tool call -> observe loop."""
        raise NotImplementedError  # TODO(Phase2/TV4)

