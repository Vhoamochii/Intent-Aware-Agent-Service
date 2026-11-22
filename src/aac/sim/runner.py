"""Episode loop: plan -> act -> observe -> update belief -> (replan) -> decide."""

from __future__ import annotations

from dataclasses import dataclass, field

from aac.algorithms.base import Action, Composer, ProblemInstance
from aac.model.capability import Decision
from aac.model.resources import ResourceVector
from aac.sim.environment import Environment


@dataclass
class EpisodeResult:
    composer: str
    decision: Decision
    correct: bool
    confidence: float
    consumed: ResourceVector
    budget_violated: bool
    actions: list[Action] = field(default_factory=list)
    planning_time_s: float = 0.0


def run_episode(composer: Composer, instance: ProblemInstance, env: Environment, max_steps: int = 50) -> EpisodeResult:
    """Run one episode of `composer` against `env` and collect metrics inputs."""
    raise NotImplementedError  # TODO(M1)
