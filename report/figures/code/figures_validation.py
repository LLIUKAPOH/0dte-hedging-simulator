"""Daily autocorrelations (Seminars 11–12) and the timing of hedge orders.

Prepared with OpenAI Codex (https://openai.com/codex/). Run from any directory.
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
import numpy as np

# Localized text for the Russian edition of the report.
import json as _json
RU = _json.loads((Path(__file__).resolve().parents[2] / "Report.ru.json").read_text(encoding="utf-8"))

REPORT = Path(__file__).resolve().parents[2]
STUDY = REPORT.parent / "comparison/SPY-market-data/course-validation"
BLUE, COPPER, BAND, INK = "#2449aa", "#a34720", "#dce7ff", "#11264b"


def read_series():
    with (STUDY / "autocorrelation.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    series = {}
    for metric in ("r", "abs_r"):
        for name in ("SPY", "v5"):
            selected = sorted((r for r in rows if r["variant"] == name and r["metric"] == metric),
                              key=lambda r: int(r["lag"]))
            assert [int(r["lag"]) for r in selected] == list(range(1, 21))
            for key in (["mean"] if name == "SPY" else ["mean", "p10", "p90"]):
                series[metric, name, key] = np.array([float(r[key]) for r in selected])
    return series


def draw():
    data = read_series()
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.6,
                         "text.color": INK, "xtick.color": INK, "ytick.color": INK,
                         "svg.hashsalt": "v5-acf-report"})
    fig, axes = plt.subplots(ncols=2, figsize=(7.35, 2.42), sharey=True)
    fig.subplots_adjust(left=0.078, right=0.99, top=0.85, bottom=0.29, wspace=0.085)
    lags = np.arange(1, 21)
    for ax, metric, title in zip(axes, ("r", "abs_r"),
                                 (RU["daily_returns"], RU["absolute_daily_returns"])):
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold", color=INK, pad=7)
        ax.set_xlim(0.6, 20.45)
        ax.set_xticks([1, 5, 10, 15, 20])
        ax.set_ylim(-0.15, 0.22)
        ax.set_yticks([-0.1, 0.0, 0.1, 0.2])
        ax.yaxis.set_major_formatter(FuncFormatter(
            lambda x, pos: f"{x:g}".replace("-", "−").replace(".", ",")))
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0, pad=4)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#c7d5e9", linewidth=.6)
        ax.fill_between(lags, data[metric, "v5", "p10"], data[metric, "v5", "p90"],
                        color=BAND, linewidth=0)
        ax.axhline(0, color="#7386a0", linewidth=.76)
        ax.plot(lags, data[metric, "SPY", "mean"], color=COPPER, marker="s",
                markersize=2.9, markeredgewidth=0, linewidth=1.0)
        ax.plot(lags, data[metric, "v5", "mean"], color=BLUE, marker="o",
                markersize=3.6, markeredgewidth=0, linewidth=1.6)
    handles = [Line2D([], [], color=BLUE, marker="o", markersize=4.2, label=RU["v5_mean"]),
               Patch(facecolor=BAND, label=RU["v5_10th_90th_percentiles"]),
               Line2D([], [], color=COPPER, marker="s", markersize=3.8, label="SPY")]
    fig.legend(handles=handles, ncol=3, loc="lower center", frameon=False, fontsize=9.7,
               columnspacing=1.6, handletextpad=.52, handlelength=1.8, borderaxespad=.12)
    fig.savefig(REPORT / "figures/market-acf.svg", metadata={"Date": None})
    plt.close(fig)


def draw_schedules():
    """Same trading interval for each dealer, with common or staggered auctions."""
    source = REPORT.parent / "comparison/hedge-frequency-and-rv/h3-current-schedule-phases"
    with (source / "summary.csv").open(newline="") as f:
        rows = {(int(r["gamma"]), int(r["h"]), r["phase"]): r for r in csv.DictReader(f)
                if r["k"] == "1" and r["contrast"] == "current-fixed"
                and r["phase"] in ("spread", "pooled") and r["h"] != "1"}
    assert len(rows) == 12
    fig, axes = plt.subplots(ncols=2, figsize=(7.35, 2.54))
    fig.subplots_adjust(left=.108, right=.963, top=.82, bottom=.3, wspace=.37)
    for ax, sign, title in zip(axes, (1, -1), (RU["long_gamma"], RU["short_gamma"])):
        ax.set_title(title, loc="left", fontsize=10.5, color=INK, fontweight="bold", pad=9)
        ax.axvline(0, linewidth=1.0, color="#7386a0")
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#d8e2f4", linewidth=.65)
        ax.set_yticks([2, 1, 0], [RU["label_3_min"], RU["label_5_min"], RU["label_15_min"]])
        ax.set_ylim(-.45, 2.45)
        if sign == 1:
            ax.set_xlim(-.045, .011)
            ax.set_xticks([-.04, -.03, -.02, -.01, 0, .01])
        else:
            ax.set_xlim(-.002, .119)
            ax.set_xticks([0, .02, .04, .06, .08, .10])
        ax.xaxis.set_major_formatter(FuncFormatter(
            lambda x, pos: f"{x:g}".replace("-", "−").replace(".", ",")))
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0, pad=5, labelsize=8.9)
        for phase, marker, color, offset in [("pooled", "o", BLUE, .12), ("spread", "s", COPPER, -.12)]:
            group = [rows[sign, h, phase] for h in (3, 5, 15)]
            m, lo, hi = np.array([[float(r[k]) for k in ("mean", "lo", "hi")] for r in group]).T
            ax.errorbar(m, np.array([2, 1, 0])+offset, xerr=[m-lo, hi-m], color=color,
                        linewidth=1.5, capsize=3.5, capthick=1.2, fmt=marker, markersize=4.8)
    fig.legend(handles=[Line2D([], [], marker=marker, color=color, markersize=5, linestyle="", label=text)
                        for marker, color, text in [("o", BLUE, RU["all_dealers_trade_together"]),
                                                     ("s", COPPER, RU["dealer_groups_trade_at_staggered_times"])]],
               ncol=2, frameon=False, loc="lower center", fontsize=9.8, columnspacing=2,
               handlelength=.9, handletextpad=.4, borderaxespad=.22)
    fig.savefig(REPORT / "figures/hedge-timing.svg", metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    draw()
    draw_schedules()
