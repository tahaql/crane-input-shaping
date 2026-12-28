"""Assemble a short PDF from the generated study outputs."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.image as mpimg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=Path("results"))
    args = parser.parse_args()
    root = args.results
    metrics = json.loads((root / "metrics.json").read_text())["metrics"]
    with PdfPages(root / "portfolio-report.pdf") as pdf:
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.text(.09, .92, "Single-axis crane", fontsize=24, weight="bold")
        fig.text(.09, .88, "Input shaping | Simulation study", fontsize=15, color="#345674")
        fig.text(.09, .80, "Objective", fontsize=14, weight="bold")
        fig.text(.09, .76, "Compare unshaped, ZV and ZVD commands for a suspended load.\n"
                 "Evaluate residual sway, command duration and frequency mismatch.", fontsize=11, linespacing=1.6)
        fig.text(.09, .67, "Nominal simulation", fontsize=14, weight="bold")
        lines = ["Command       Duration (s)       Residual envelope (deg)"]
        for kind, m in metrics.items():
            lines.append(f'{kind:12s}       {m["command_duration_s"]:.3f}                    {m["residual_envelope_deg"]:.6f}')
        fig.text(.09, .61, "\n".join(lines), fontsize=10, family="monospace", linespacing=1.8)
        fig.text(.09, .43, "Interpretation", fontsize=14, weight="bold")
        fig.text(.09, .38, "Shaping delays the command to reduce excitation of the pendulum.\n"
                 "The residual is an equivalent linear-mode envelope evaluated at\n"
                 "each command's end using a nonlinear simulation state.", fontsize=11, linespacing=1.6)
        fig.text(.09, .24, "Limitations", fontsize=14, weight="bold")
        fig.text(.09, .19, "Fixed cable length, point load, zero initial sway and ideal prescribed\n"
                 "acceleration. Results are simulated, with no hardware validation.\n"
                 "The separate PD servo example includes lag and saturation.", fontsize=11, linespacing=1.6)
        pdf.savefig(fig)
        plt.close(fig)
        for title, image in [("Command and sway histories", root / "comparison.png"),
                             ("Frequency mismatch", root / "sensitivity.png")]:
            fig = plt.figure(figsize=(8.27, 11.69))
            fig.text(.09, .92, title, fontsize=18, weight="bold")
            ax = fig.add_axes([.04, .20, .92, .66])
            ax.imshow(mpimg.imread(image))
            ax.axis("off")
            pdf.savefig(fig)
            plt.close(fig)


if __name__ == "__main__":
    main()
