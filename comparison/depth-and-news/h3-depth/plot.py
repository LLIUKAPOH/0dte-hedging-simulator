# OpenAI Codex (https://openai.com/codex/).
"""Draw H3 across relative market depths from summary.csv. OpenAI Codex."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, NullLocator
import numpy as np


HERE = Path(__file__).resolve().parent
DEPTHS = np.array([.5,.75,1,1.25,1.5,1.75,2,2.25,2.5,3,4,6,8,12])
STYLES = (("#176380", "o", "-"), ("#a74525", "s", "--"))


def read_summary(path):
    data = {}
    with path.open(newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            x = float(row["depth"])
            n, k = int(row["n"]), int(row["stabilized"])
            p, median = float(row["p_holm"]), float(row["median_delta_pp"])
            series = data.setdefault(row["version"], {})
            if x in series or not 0 <= k <= n or not n or not 0 <= p <= 1 or not np.isfinite(median):
                raise ValueError(f"Invalid or duplicate summary at {row['version']}, D={x}")
            series[x] = (100*k/n, median, p)
    if not data or any(sorted(series) != list(DEPTHS) for series in data.values()):
        raise ValueError("Expected the complete depth sweep for every version")
    return {v: np.array([series[x] for x in DEPTHS]) for v, series in sorted(data.items())}


def detail_indices(data):
    # Show the actually evaluated depths bracketing the first 50% crossings.
    positions = []
    for series in data.values():
        flag = series[:,0] >= 50
        switches = np.flatnonzero(flag[1:] != flag[:-1])
        if len(switches):
            positions.extend((switches[0], switches[0]+1))
    if not positions:
        return np.arange(7)
    lo, hi = min(positions), max(positions)
    return np.arange(lo,hi+1)


def ru_number(x, _=None):
    return f"{x:g}".replace(".", ",").replace("-", "−")


def draw(data, output):
    fig, axes = plt.subplots(2, 2, figsize=(11,7.1), layout="constrained")
    fig.suptitle("Влияние дельта-хеджирования при положительной гамме", fontsize=16, fontweight="bold")
    main, detail = np.arange(len(DEPTHS)), detail_indices(data)
    for r, indices in enumerate((main, detail)):
        for col, title in enumerate(("Доля прогонов со снижением волатильности",
                                     "Медиана изменения дневной волатильности")):
            ax = axes[r,col]
            x = DEPTHS[indices]
            if r == 0:
                ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
                ax.set_xscale("log")
                ticks = [.5,.75,1,1.5,2,3,4,6,8,12]
            else:
                ticks = list(x) if len(x) <= 8 else [t for t in x if t*2 == int(t*2)]
            ax.set_xticks(ticks, [ru_number(t) for t in ticks])
            ax.xaxis.set_minor_locator(NullLocator())
            ax.set_xlabel("Глубина, × базовая" if r==0 else "Глубина, × базовая · крупный план")
            ax.yaxis.set_major_formatter(FuncFormatter(ru_number))
            ax.set_ylabel("% прогонов" if col==0 else "Изменение, п.п.")
            ax.grid(axis="y", color="#d6d9da", lw=.7)
            ax.axhline(50 if col==0 else 0, color="#45494b", ls=":", lw=1.2)
            if col==0:
                ax.set_ylim(-4,104)
                ax.set_yticks((0,25,50,75,100))
            for j,(name,series) in enumerate(data.items()):
                color,marker,ls = STYLES[j % len(STYLES)]
                y = series[indices,col]
                ax.plot(x, y, ls=ls, color=color, marker=marker, ms=5, mfc="white", label=name)
                if col==0:
                    sig = series[indices,2] < .05
                    ax.scatter(x[sig], y[sig], s=20, color=color, marker=marker, zorder=4)
            ax.spines[["top","right"]].set_visible(False)
    axes[0,1].legend(loc="best", frameon=False)
    sig_key = Line2D([],[], ls="", marker="o", ms=5, color="#4a4a4a")
    axes[0,0].legend(handles=[sig_key], labels=["Закрашено: p Холма < 0,05"], loc="best", frameon=False, fontsize=8)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=175, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE/"summary.csv")
    parser.add_argument("--output", type=Path, default=HERE/"h3_depth.png")
    args = parser.parse_args()
    draw(read_summary(args.input), args.output)
