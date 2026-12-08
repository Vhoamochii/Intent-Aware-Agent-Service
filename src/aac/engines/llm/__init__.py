"""LLM Agent Engine (TV4): local 1-4B quantized Instruct model with strict JSON & bounded tool loop."""

from aac.engines.llm.agent import LLMAgentEngine
from aac.engines.llm.config import LLMBackend, LLMConfig
from aac.engines.llm.fallback import FallbackSignal, build_fallback_signal
from aac.engines.llm.json_parser import ParsedLLMOutput, StrictJSONParser
from aac.engines.llm.model_adapter import (
    BaseModelAdapter,
    ChatMessage,
    LlamaCppAdapter,
    ModelResponse,
    OllamaAdapter,
)
from aac.engines.llm.prompts import PromptBuilder

__all__ = [
    "BaseModelAdapter",
    "ChatMessage",
    "FallbackSignal",
    "LLMAgentEngine",
    "LLMBackend",
    "LLMConfig",
    "LlamaCppAdapter",
    "ModelResponse",
    "OllamaAdapter",
    "ParsedLLMOutput",
    "PromptBuilder",
    "StrictJSONParser",
    "build_fallback_signal",
]

