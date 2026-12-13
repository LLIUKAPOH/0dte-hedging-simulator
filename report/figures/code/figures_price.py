"""Report panels for paired prices and rolling freezes. Generated with OpenAI Codex (https://openai.com/codex/)."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, MaxNLocator, NullLocator

# Localized text for the Russian edition of the report.
import json as _json
RU = _json.loads((Path(__file__).resolve().parents[2] / "Report.ru.json").read_text(encoding="utf-8"))

REPORT = Path(__file__).resolve().parents[2]
DATA = REPORT.parent / "comparison" / "dealer-hedging/h3-price-paths"
COLORS = {1: "#2349a8", 3: "#ae5225", 5: "#805397", 15: "#237981"}


def draw(filename, xfield, output, x_label):
    with (DATA / filename).open() as source:
        rows = list(csv.DictReader(source))
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 2.95), sharey=True)
    for ax, gamma in zip(axes, (1, -1)):
        for interval, color in COLORS.items():
            series = [r for r in rows if int(r["gamma"]) == gamma and int(r["hedge"]) == interval]
            if xfield == "horizon":
                series = [r for r in series if float(r["depth"]) == 1.]
            series.sort(key=lambda r: float(r[xfield]))
            ax.plot([float(r[xfield]) for r in series], [float(r["mean_abs_pct"]) for r in series],
                    label=f"{interval}{RU['minute_suffix']}", color=color, lw=2)
        ax.set_title(RU["long_gamma"] if gamma > 0 else RU["short_gamma"], fontsize=11)
        ax.set_xlabel(x_label, fontsize=9)
        if xfield == "depth":
            ax.set_xscale("log", base=2)
            ax.xaxis.set_major_locator(FixedLocator([.5, 1, 2, 4, 8, 12]))
            ax.xaxis.set_minor_locator(NullLocator())
        else:
            ax.set_xticks([1, 3, 5, 8, 12, 16])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}".replace(".", ",")))
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:g}".replace(".", ",")))
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=8)
        ax.grid(alpha=.18)
        ax.set_ylim(bottom=0)
    axes[0].set_ylabel(RU["mean_absolute_price_gap"], fontsize=9)
    fig.legend(*axes[0].get_legend_handles_labels(), ncol=4, loc="lower center", frameon=False, fontsize=9)
    fig.subplots_adjust(left=.11, right=.98, bottom=.32, top=.86, wspace=.15)
    fig.savefig(REPORT / "figures" / output, dpi=185, facecolor="white")
    plt.close(fig)


def freeze_curve():
    with (DATA / "freeze_summary.csv").open() as source:
        series = sorted((r for r in csv.DictReader(source)
                         if float(r["depth"]) == 1 and int(r["gamma"]) == 1 and int(r["hedge"]) == 3),
                        key=lambda r: int(r["horizon"]))
    x = [int(r["horizon"]) for r in series]
    fig, ax = plt.subplots(figsize=(8.5, 2.7))
    ax.fill_between(x, [float(r["abs_ci_low"]) for r in series],
                    [float(r["abs_ci_high"]) for r in series], color="#ccdafa", label=RU["label_95_ci_for_the_mean"])
    ax.plot(x, [float(r["mean_abs_pct"]) for r in series], color="#2349a8",
            lw=2.2, marker="o", ms=3.5, label=RU["mean_across_256_scenarios"])
    ax.set(xlabel=RU["minutes_since_the_hedge_freeze_began"], ylabel=RU["mean_absolute_price_gap"], xlim=(.7, 16.3), ylim=(0, None))
    ax.set_xticks(x)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:g}".replace(".", ",")))
    ax.grid(alpha=.18)
    ax.spines[["top","right"]].set_visible(False)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(REPORT / "figures" / "rolling-freeze.png", dpi=185)
    plt.close(fig)


if __name__ == "__main__":
    draw("path_summary.csv", "depth", "price-path-depth.png", RU["market_depth"])
    freeze_curve()
