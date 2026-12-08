"""Dataset loading, independent evaluator (TV2), and statistical metrics (TV1)."""

from aac.eval.dataset import load_ground_truth_jsonl, load_tasks_jsonl
from aac.eval.evaluator import IndependentEvaluator
from aac.eval.metrics import bootstrap_ci, paired_family_comparison, summarize_runs

__all__ = [
    "IndependentEvaluator",
    "bootstrap_ci",
    "load_ground_truth_jsonl",
    "load_tasks_jsonl",
    "paired_family_comparison",
    "summarize_runs",
]

