"""Grid-search shaper design length against a cable-length uncertainty set."""
import argparse
from dataclasses import replace
import csv
from pathlib import Path
import math
import numpy as np
from .model import Parameters, simulate


def search(p, kind, uncertainty=0.1, points=5, candidates=9, delay_penalty=0.0):
    """Minimize worst residual (rad) plus penalty (rad/s) times added duration."""
    if kind not in ("zv", "zvd"):
        raise ValueError("Choose zv or zvd")
    if not math.isfinite(uncertainty) or not 0 <= uncertainty < 1:
        raise ValueError("Uncertainty must be in [0, 1)")
    if points < 2 or candidates < 1:
        raise ValueError("Need at least two uncertainty points and one candidate")
    if not math.isfinite(delay_penalty) or delay_penalty < 0:
        raise ValueError("Delay penalty must be finite and nonnegative")
    actual_lengths = p.length * (1 + np.linspace(-uncertainty, uncertainty, points))
    design_lengths = sorted(set([p.length, *actual_lengths,
                                *np.linspace(actual_lengths[0], actual_lengths[-1], candidates)]))
    rows = []
    for design in design_lengths:
        runs = [simulate(replace(p, length=float(length)), kind, design_length=float(design))
                for length in actual_lengths]
        worst = max(r["residual"] for r in runs)
        added = runs[0]["finish"] - p.move_time
        rows.append({"design_length_m": float(design), "worst_residual_rad": worst,
                     "added_time_s": added, "score_rad": worst + delay_penalty*added})
    return sorted(rows, key=lambda row: row["score_rad"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("zv", "zvd"), default="zvd")
    parser.add_argument("--length", type=float, default=1.0)
    parser.add_argument("--uncertainty", type=float, default=0.1,
                        help="Fractional cable-length uncertainty, e.g. 0.1 for ±10%%")
    parser.add_argument("--points", type=int, default=5)
    parser.add_argument("--candidates", type=int, default=9)
    parser.add_argument("--delay-penalty", type=float, default=0.0, help="Penalty in rad/s")
    parser.add_argument("--output", type=Path, default=Path("results/optimization.csv"))
    args = parser.parse_args()
    try:
        rows = search(Parameters(length=args.length), args.kind, args.uncertainty,
                      args.points, args.candidates, args.delay_penalty)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("Best grid candidate", rows[0])
    print("Saved", args.output)


if __name__ == "__main__":
    main()
