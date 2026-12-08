"""Configuration schema for TV4 LLM Agent (local 1-4B quantized models via Ollama / llama.cpp)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class LLMBackend(str, Enum):
    OLLAMA = "ollama"
    LLAMA_CPP = "llama_cpp"
    API_REF = "api_ref"  # Optional free-API reference in Phase 4 (always reported separately)


@dataclass(frozen=True)
class LLMConfig:
    """Locked inference and tool-loop parameters for reproducible TV4 runs."""

    backend: LLMBackend = LLMBackend.OLLAMA
    model_id: str = "qwen2.5:3b-instruct-q4_K_M"
    quantization: str = "Q4_K_M"
    base_url: str = "http://localhost:11434"
    temperature: float = 0.0
    max_tokens: int = 256
    max_turns: int = 6
    max_json_retries: int = 2
    max_tool_retries: int = 1
    timeout_s: float = 20.0
    is_reference_api: bool = False  # True only for optional Phase 4 API reference runs

