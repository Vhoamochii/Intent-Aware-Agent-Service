"""Independent Evaluator (TV2).

Grades final_state + execution_trace from TV5 against hidden GroundTruth:
- TSR: goal_state + constraints satisfied, and not timed out.
- CVR: executed constraint violations detected in trace.
- blocked_by_validator: invalid actions caught by TV5 Validator (reported separately).
- recovery_rate: recovery under S7-S14 fault/stress scenarios.
"""

from __future__ import annotations

from aac.contracts.evaluation import EpisodeLog, EvalScore
from aac.contracts.task import GroundTruth


class IndependentEvaluator:
    """Stateless grader isolated from all execution engines."""

    def evaluate(self, episode: EpisodeLog, ground_truth: GroundTruth) -> EvalScore:
        """Compute per-task EvalScore from final state, trace, and hidden ground truth."""
        raise NotImplementedError  # TODO(Phase2/TV2)

