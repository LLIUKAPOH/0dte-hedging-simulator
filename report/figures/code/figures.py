"""Build the two report figures from the saved experiments. Prepared with OpenAI Codex (https://openai.com/codex/)."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

# Localized text for the Russian edition of the report.
import json as _json
RU = _json.loads((Path(__file__).resolve().parents[2] / "Report.ru.json").read_text(encoding="utf-8"))

REPORT = Path(__file__).resolve().parents[2]
ROOT = REPORT.parent
DEPTH_RESULTS = ROOT / "comparison/depth-and-news/h3-depth-replication"
COBALT, COPPER = "#2349a8", "#ae5225"


def read_rows(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def decimal_label(value, _position):
    return f"{value:g}".replace(".", ",")


def finish(fig, ax, name):
    ax.set_axisbelow(True)
    ax.grid(axis="y", linewidth=0.6, color="#d6dce0")
    ax.tick_params(axis="both", length=0, pad=6)
    ax.xaxis.set_major_formatter(FuncFormatter(decimal_label))
    ax.set_xlabel(RU["market_depth_d"])
    output = REPORT / "figures"
    output.mkdir(exist_ok=True)
    fig.savefig(output / name, bbox_inches="tight", pad_inches=0.07, metadata={"Date": None})
    plt.close(fig)


def sensitivity():
    rows = read_rows(ROOT / "v5/results/sensitivity.csv")
    fig, ax = plt.subplots(figsize=(7.1, 2.55), layout="constrained")
    for window, color, marker, label in [
        ("day", COBALT, "o", RU["full_day"]),
        ("hour_change", COPPER, "s", RU["final_hour_minus_preceding_hour"]),
    ]:
        points = sorted((r for r in rows if r["gamma"] == "-1" and r["window"] == window),
                        key=lambda r: float(r["depth"]))
        x, y, low, high = np.array([[float(r[k]) for k in
                                    ("depth", "mean_pp", "ci95_low", "ci95_high")] for r in points]).T
        ax.errorbar(x, y, yerr=[y-low, high-y], label=label, marker=marker,
                    ms=5.5, lw=1.8, color=color, capsize=3, elinewidth=1.1)
    ax.set(xlim=(0.44, 2.08), ylim=(-0.005, 0.09), xticks=[0.5, 0.75, 1, 1.5, 2],
           ylabel=RU["hedging_effect_pp"])
    ax.yaxis.set_major_formatter(FuncFormatter(decimal_label))
    ax.legend(loc="upper right", fontsize=9)
    finish(fig, ax, "sensitivity.svg")


def replication():
    rows = read_rows(DEPTH_RESULTS / "summary.csv")
    fig, ax = plt.subplots(figsize=(7.1, 2.65), layout="constrained")
    for version, color, offset in [("v4", COBALT, (-13, 22)), ("v5", COPPER, (11, -21))]:
        points = sorted((r for r in rows if r["version"] == version), key=lambda r: float(r["depth"]))
        x, y, low, high = np.array([[float(r[k]) for k in
                                    ("depth", "fraction", "ci_low", "ci_high")] for r in points]).T
        ax.plot(x, y*100, "o-", color=color, ms=2, lw=1.65, label=version)
        ax.fill_between(x, low*100, high*100, color=color, alpha=0.11, linewidth=0)
        idx = next(i for i, row in enumerate(points) if row["support"] == "True")
        position = (x[idx], y[idx]*100)
        ax.plot(*position, "o", ms=6, mec=color, mfc="white", mew=1.8)
        label = f"{x[idx]:.2f}×".replace(".", ",")
        ax.annotate(label, position, xytext=offset, textcoords="offset points", ha="center",
                    color=color, weight="bold", fontsize=9, arrowprops={"arrowstyle": "-", "color": color})
    ax.axhline(50, ls="--", color="#5a6871", lw=0.95)
    ax.set(xlim=(0.3, 12.2), ylim=(-3, 104), xticks=[0.5, 2, 4, 6, 8, 10, 12],
           yticks=[0, 25, 50, 75, 100], ylabel=RU["pairs_with_lower_rv"])
    ax.legend(loc="lower right", ncol=2)
    finish(fig, ax, "replication.svg")


if __name__ == "__main__":
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.25, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": "#9eabb3",
                         "legend.frameon": False, "svg.hashsalt": "finmath-report"})
    sensitivity()
    replication()
