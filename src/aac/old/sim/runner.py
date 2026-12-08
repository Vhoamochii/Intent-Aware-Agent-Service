"""Episode loop: plan -> call -> observe -> update context -> (replan) -> stop and act."""

from __future__ import annotations

from dataclasses import dataclass, field

from aac.algorithms.base import Action, Composer, ProblemInstance
from aac.model.capability import Decision
from aac.model.resources import ResourceVector
from aac.sim.environment import Environment


@dataclass
class EpisodeResult:
    """Raw outcome of one episode. TSR and averages are computed in eval/metrics.py.

    Whether missing the deadline or exceeding the budget counts as task failure
    is open (ROADMAP §9), so those flags are kept apart from `correct`.

    Attributes:
        composer: Composer name.
        decision: Final action y.
        correct: y == y*(theta*).
        unsafe: y is unsafe in theta*.
        confidence: Decision confidence when stopping.
        c_net: Orchestration Cost of the episode (byte-link).
        latency: TaskLatency (ms).
        consumed: ResourceUsage.
        budget_violated: consumed exceeds B.
        deadline_violated: latency exceeds D.
        retries: Retransmissions over the episode.
        actions: Calls made, in order.
        planning_time_s: Time spent in plan().
    """

    composer: str
    decision: Decision
    correct: bool
    unsafe: bool
    confidence: float
    c_net: float
    latency: float
    consumed: ResourceVector
    budget_violated: bool
    deadline_violated: bool
    retries: int = 0
    actions: list[Action] = field(default_factory=list)
    planning_time_s: float = 0.0


def run_episode(composer: Composer, instance: ProblemInstance, env: Environment, max_steps: int = 50) -> EpisodeResult:
    """Run one episode of `composer` against `env` and collect metrics inputs."""
    raise NotImplementedError  # TODO(M1)
