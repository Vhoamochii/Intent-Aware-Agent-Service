"""Plots for H1-H3 (ROADMAP §6). matplotlib is imported lazily."""

from __future__ import annotations

from pathlib import Path


def plot_cost_vs_budget(summary: dict, out_path: str | Path) -> None:
    """E[cost] and success rate vs budget tightness beta, one line per composer (H3)."""
    raise NotImplementedError  # TODO(M5)


def plot_runtime_scaling(summary: dict, out_path: str | Path) -> None:
    """Planning time vs instance size for A3 vs A4 (H1, H2)."""
    raise NotImplementedError  # TODO(M5)
