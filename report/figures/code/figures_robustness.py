# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Minute-RV H1/H2 contrasts in the common 256-scenario market checks."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd

# Localized text for the Russian edition of the report.
import json as _json
RU = _json.loads((Path(__file__).resolve().parents[2] / "Report.ru.json").read_text(encoding="utf-8"))

FIGURES = Path(__file__).resolve().parents[1]
CHECKS = FIGURES.parents[1] / "comparison/hypothesis-checks/four-market-checks"


def plot():
    depth = pd.read_csv(CHECKS / "01-depth/hypotheses.csv").query("step == 1")
    books = pd.read_csv(CHECKS / "02-strikes/summary.csv").query("step == 1")
    execution = pd.read_csv(CHECKS / "03-execution/hypotheses.csv").query("step == 1")
    rows = [
        (RU["baseline_v5"], depth.query('mode == "constant"').set_index("h"), "ci_low", "ci_high"),
        (RU["depth_falls_after_a_large_price_move"], depth.query('mode == "event"').set_index("h"), "ci_low", "ci_high"),
        (RU["five_strikes"], books.query('portfolio == "wide"').set_index("hypothesis"), "lo", "hi"),
        (RU["five_strikes_with_matched_opening_gamma"], books.query('portfolio == "wide_gamma"').set_index("hypothesis"), "lo", "hi"),
        (RU["price_limits_and_spreads"], execution.query('regime == "both"').set_index("hypothesis"), "lo95_pp", "hi95_pp"),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.3), sharey=True)
    for ax, h, title in zip(axes, ("H1","H2"), (RU["h1_full_day_effect"], RU["h2_change_in_the_final_hour"])):
        for i, (_, data, lo, hi) in enumerate(rows):
            r = data.loc[h]
            middle = r["mean_pp"]
            color = "#ae5225" if middle < 0 else "#2349a8"
            ax.errorbar(middle, i, xerr=[[middle-r[lo]],[r[hi]-middle]], fmt="o",
                        color=color, capsize=3, ms=4.3, linewidth=1.4)
        ax.set_xlim(-.031,.133)
        ax.set_xticks([-.025,0,.025,.05,.075,.1,.125])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:.3f}".rstrip("0").rstrip(".").replace(".",",") if v else "0"))
        ax.axvline(0, color="#637895", lw=.85)
        ax.grid(axis="x", color="#d6dfed", lw=.55)
        ax.set_axisbelow(True)
        ax.set_title(title, fontsize=11, loc="left", color="#11264b")
        ax.tick_params(axis="x", labelsize=7)
        ax.tick_params(axis="y",length=0)
        ax.spines[["top","left","right"]].set_visible(False)
        ax.set_xlabel(RU["rv_contrast_pp"],fontsize=9)
    axes[0].set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=9)
    axes[0].set_ylim(len(rows)-.5,-.5)
    fig.subplots_adjust(left=.25,right=.98,bottom=.18,top=.87,wspace=.12)
    fig.savefig(FIGURES / "robustness-h1-h2.png", dpi=210,facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    plot()
