"""Task routing layer (Phase 4): Always-LLM, Static Router (TV3), Adaptive Router (TV1)."""

from aac.routers.adaptive_router import AdaptiveRouter
from aac.routers.base import AlwaysLLMRouter, BaseRouter, RoutingDecision
from aac.routers.static_router import StaticRouter

__all__ = ["AdaptiveRouter", "AlwaysLLMRouter", "BaseRouter", "RoutingDecision", "StaticRouter"]

