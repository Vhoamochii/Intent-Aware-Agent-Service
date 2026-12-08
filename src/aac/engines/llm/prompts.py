"""Track A / Track B prompt construction with device, policy, and missing-info guards (TV4).

Key invariant per plan:
- Track A uses natural-language `query`; Track B uses structured `goal`/`event` + `policy`.
- Missing fields kept as `null` must NEVER be fabricated; prompt instructs the model to
  call `clarify` or stop safely (`reject`) when required information is missing.
- Prompts are tuned strictly on pilot/train/dev and locked before Phase 3 test runs.
"""

from __future__ import annotations

from typing import Any, Sequence

from aac.contracts.task import TaskInput
from aac.engines.llm.model_adapter import ChatMessage


class PromptBuilder:
    """Builds system, user, observation, and JSON-repair messages for TV4 LLM Agent."""

    def build_initial_messages(
        self,
        task: TaskInput,
        device_schemas: Sequence[dict[str, Any]] | None = None,
    ) -> list[ChatMessage]:
        """Construct [system, user] messages for Track A or Track B."""
        raise NotImplementedError  # TODO(Phase2/TV4)

    def build_tool_observation_message(self, tool_name: str, result_payload: dict[str, Any]) -> ChatMessage:
        """Format a TV5 ToolResult observation to feed back into the bounded tool loop."""
        raise NotImplementedError  # TODO(Phase2/TV4)

    def build_json_repair_message(self, raw_text: str, parse_error: str) -> ChatMessage:
        """Prompt the 1-4B model to re-emit valid tool/action JSON after a formatting error."""
        raise NotImplementedError  # TODO(Phase2/TV4)

