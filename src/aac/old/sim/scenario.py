"""Scenario generators (ROADMAP §4, §6).

S1: the main scenario, to be chosen per ROADMAP §4.1. Until then the
placeholder is smart irrigation (§4.2): Theta = {heavy, light, none} x {dry, wet},
Y = {irrigate, skip}, agents rain_1 (quick/precise), soil_1..3, weather_api
(cloud), camera_1.
S2 synthetic: random geometric graph with N agents, |K| capabilities, |Theta| states.

Config schema: see experiments/configs/smart_irrigation.yaml (task with goal,
rho, epsilon, deadline and budget; links with loss; modes with message sizes).
yaml is imported lazily so the skeleton imports without deps.
"""

from __future__ import annotations

from pathlib import Path

from aac.algorithms.base import ProblemInstance


def load_config(path: str | Path) -> dict:
    """Read a scenario YAML file from experiments/configs/."""
    raise NotImplementedError  # TODO(M1)


def make_smart_irrigation(config: dict) -> ProblemInstance:
    """Build the S1 placeholder (smart irrigation) instance from a config dict."""
    raise NotImplementedError  # TODO(M1)


def make_synthetic(config: dict, seed: int) -> ProblemInstance:
    """Build an S2 synthetic instance for scaling experiments."""
    raise NotImplementedError  # TODO(M5)
