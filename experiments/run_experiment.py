"""Experiment entry point (ROADMAP §6).

Usage (from M1 on):
    python experiments/run_experiment.py --config experiments/configs/smart_irrigation.yaml
"""

from __future__ import annotations

import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run composition experiments.")
    parser.add_argument("--config", required=True, help="Scenario YAML file")
    parser.add_argument("--composers", nargs="*", help="Override composer list from config")
    parser.add_argument("--episodes", type=int, help="Override number of episodes")
    parser.add_argument("--seed", type=int, help="Override random seed")
    parser.add_argument("--out", default="results", help="Output directory")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    raise NotImplementedError(f"M1: load {args.config}, run episodes, summarize, save to {args.out}")


if __name__ == "__main__":
    main()
