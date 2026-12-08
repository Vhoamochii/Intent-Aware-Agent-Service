"""Plots for the hypotheses in ROADMAP §6. matplotlib is imported lazily."""

from __future__ import annotations

from pathlib import Path


def plot_cost_vs_tsr(summary: dict, out_path: str | Path) -> None:
    """C_net vs TSR, one point (or one line when sweeping rho) per composer (H1, H3, H4)."""
    raise NotImplementedError  # TODO(M5)


def plot_runtime_scaling(summary: dict, out_path: str | Path) -> None:
    """Planning time vs instance size for A3 vs A4 (H5, H6)."""
    raise NotImplementedError  # TODO(M5)
