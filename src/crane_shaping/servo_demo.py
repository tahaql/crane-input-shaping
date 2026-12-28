"""Compare shaped and unshaped commands with a lagged position servo."""
import argparse
import csv
import json
from pathlib import Path
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from .model import Parameters
from .feedback import simulate_servo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results/servo"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    p = Parameters()
    metrics = {}
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), constrained_layout=True)
    for kind in ("none", "zv", "zvd"):
        r = simulate_servo(p, kind)
        i = int(np.argmin(abs(r["t"]-r["finish"])))
        metrics[kind] = {"command_duration_s": r["finish"],
                         "position_error_at_command_end_m": float(p.distance-r["x"][i]),
                         "sway_at_command_end_deg": math.degrees(r["angle"][i]),
                         "peak_sway_deg": float(np.max(abs(np.degrees(r["angle"]))))}
        with (args.output / f"{kind}.csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["time_s", "reference_m", "position_m", "velocity_m_s",
                             "acceleration_m_s2", "sway_rad", "sway_rate_rad_s"])
            writer.writerows(zip(*(r[k] for k in ("t", "reference", "x", "velocity", "accel", "angle", "rate"))))
        axes[0].plot(r["t"], r["x"], label=kind)
        axes[1].plot(r["t"], np.degrees(r["angle"]), label=kind)
    for ax, label in zip(axes, ("Position [m]", "Sway [deg]")):
        ax.set_ylabel(label)
        ax.set_xlabel("Time [s]")
        ax.grid(alpha=0.3)
        ax.legend()
    fig.savefig(args.output / "servo.png", dpi=160)
    plt.close(fig)
    (args.output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
