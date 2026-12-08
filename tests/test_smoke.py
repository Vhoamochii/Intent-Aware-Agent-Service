"""Phase 1 smoke test: every module of the new Beyond LLM-First skeleton imports cleanly."""

import importlib

import pytest

MODULES = [
    "aac",
    "aac.old",
    # Shared contracts (TV1, approved with TV2 & TV5)
    "aac.contracts",
    "aac.contracts.task",
    "aac.contracts.engine",
    "aac.contracts.evaluation",
    # Environment, Tool API, Validator, MQTT, Runner (TV5)
    "aac.env",
    "aac.env.registry",
    "aac.env.validator",
    "aac.env.api",
    "aac.env.simulator",
    "aac.env.mqtt_adapter",
    "aac.env.runner",
    # Execution engines (Rule TV3, ML TV1, LLM TV4)
    "aac.engines",
    "aac.engines.base",
    "aac.engines.rule",
    "aac.engines.rule.parser",
    "aac.engines.rule.engine",
    "aac.engines.ml",
    "aac.engines.ml.features",
    "aac.engines.ml.engine",
    "aac.engines.llm",
    "aac.engines.llm.config",
    "aac.engines.llm.model_adapter",
    "aac.engines.llm.prompts",
    "aac.engines.llm.json_parser",
    "aac.engines.llm.agent",
    "aac.engines.llm.fallback",
    # Routers (Phase 4: TV1 & TV3)
    "aac.routers",
    "aac.routers.base",
    "aac.routers.static_router",
    "aac.routers.adaptive_router",
    # Evaluation & statistical analysis (TV2 & TV1)
    "aac.eval",
    "aac.eval.dataset",
    "aac.eval.evaluator",
    "aac.eval.metrics",
]


@pytest.mark.parametrize("name", MODULES)
def test_import(name):
    importlib.import_module(name)
