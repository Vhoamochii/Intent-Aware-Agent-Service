"""M0 smoke test: every module of the skeleton imports cleanly."""

import importlib

import pytest

MODULES = [
    "aac",
    "aac.model.capability",
    "aac.model.agent",
    "aac.model.network",
    "aac.model.resources",
    "aac.model.belief",
    "aac.algorithms.base",
    "aac.algorithms.static_sfc",
    "aac.algorithms.greedy",
    "aac.algorithms.state_expanded_sp",
    "aac.algorithms.budgeted_search",
    "aac.algorithms.adaptive_ao_star",
    "aac.algorithms.bounded_rollout",
    "aac.sim.scenario",
    "aac.sim.environment",
    "aac.sim.runner",
    "aac.eval.metrics",
    "aac.eval.plots",
]


@pytest.mark.parametrize("name", MODULES)
def test_import(name):
    importlib.import_module(name)
