"""Strict JSON extraction and schema validation for 1-4B local model outputs (TV4).

Expected formats:
1. Tool invocation:
   {"tool": "execute_action", "args": {"device": "fan", "operation": "on"}}
2. Terminal status decision:
   {"status": "execute" | "clarify" | "reject", "actions": [...], "question": ..., "reason": ...}
"""

from __future__ import annotations

from dataclasses import dataclass

from aac.contracts.engine import EngineResponse, ToolCall


@dataclass(frozen=True)
class ParsedLLMOutput:
    """Result of parsing one raw LLM completion."""

    ok: bool
    tool_call: ToolCall | None = None
    final_response: EngineResponse | None = None
    error: str | None = None


class StrictJSONParser:
    """Parses raw LLM text into a validated ToolCall or terminal EngineResponse."""

    ALLOWED_TOOLS: frozenset[str] = frozenset(
        {"list_devices", "read_sensor", "execute_action", "clarify"}
    )

    def parse(self, raw_text: str) -> ParsedLLMOutput:
        """Extract JSON (handling markdown fences) and validate against allowed tool/status schema."""
        raise NotImplementedError  # TODO(Phase2/TV4)

