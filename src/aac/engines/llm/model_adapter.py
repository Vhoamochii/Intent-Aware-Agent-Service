"""Local model inference adapters for Ollama and llama.cpp (TV4).

HTTP/client libraries (e.g. httpx/requests/llama_cpp) are imported lazily so the
module stays importable without optional runtime dependencies.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Sequence

from aac.engines.llm.config import LLMConfig


@dataclass(frozen=True)
class ChatMessage:
    role: str  # system | user | assistant | tool
    content: str


@dataclass(frozen=True)
class ModelResponse:
    """Raw completion returned by an LLM backend, with token & timing telemetry."""

    text: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_s: float = 0.0
    raw_meta: dict[str, Any] = field(default_factory=dict)


class BaseModelAdapter(ABC):
    """Abstract inference client shared by Ollama, llama.cpp, and mock test doubles."""

    def __init__(self, config: LLMConfig) -> None:
        self.config = config

    @abstractmethod
    def generate(self, messages: Sequence[ChatMessage], timeout_s: float | None = None) -> ModelResponse:
        """Run one deterministic generation call within `timeout_s`."""


class OllamaAdapter(BaseModelAdapter):
    """Adapter calling a local Ollama server (/api/chat) with structured JSON instructions."""

    def generate(self, messages: Sequence[ChatMessage], timeout_s: float | None = None) -> ModelResponse:
        raise NotImplementedError  # TODO(Phase1-2/TV4)


class LlamaCppAdapter(BaseModelAdapter):
    """Adapter calling local llama.cpp server (OpenAI-compatible /v1/chat/completions) or bindings."""

    def generate(self, messages: Sequence[ChatMessage], timeout_s: float | None = None) -> ModelResponse:
        raise NotImplementedError  # TODO(Phase1-2/TV4)

