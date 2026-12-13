# OpenAI Codex (https://openai.com/codex/).
"""Visualize the four paired H3 depth sweeps from summary.csv. OpenAI Codex."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator
import numpy as np


HERE = Path(__file__).resolve().parent
GRID = (.5,.75,1.,1.25,1.5,1.75,2.,2.25,2.5,3.,4.,6.,8.,12.)
STYLE = {
    "v4": ("v4", "#21678a", "o", "-"),
    "reaction_only": ("Только реакция", "#006e53", "^", "--"),
    "amplitude_only": ("Только амплитуда", "#77528f", "D", "-."),
    "v5": ("v5", "#b34a23", "s", ":"),
}


def read(path):
    rows = {}
    with path.open(newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            key = row["case"], float(row["depth"])
            k, n, p = int(row["stabilized"]), int(row["n"]), float(row["p_holm"])
            if key in rows or not 0 <= k <= n or n <= 0 or not 0 <= p <= 1:
                raise ValueError(f"Invalid or duplicate observation {key}")
            rows[key] = (k,n,p)
    if set(rows) != {(s,d) for s in STYLE for d in GRID}:
        raise ValueError("Expected four cases on all 14 original depths")
    sizes = {n for _,n,_ in rows.values()}
    if len(sizes) != 1:
        raise ValueError("A common count threshold requires equal eligible seed counts")
    return rows,sizes.pop()


def draw(rows,n,output):
    fig = plt.figure(figsize=(12.8,6.8),layout="constrained")
    grid = fig.add_gridspec(2,1,height_ratios=(3.45,1.45))
    ax = fig.add_subplot(grid[0])
    table = fig.add_subplot(grid[1],sharex=ax)
    fig.suptitle("В скольких прогонах хеджирование снизило дневную волатильность?",
                 x=.5,fontsize=16,fontweight="bold")
    ax.set_title("Положительная гамма дилеров · {} парных прогонов на каждую глубину".format(n),
                 fontsize=11, color="#3e4852",pad=7)
    x = np.array(GRID)
    ax.set_xscale("log")
    ax.set_xlim(GRID[0]/1.06,GRID[-1]*1.06)
    ax.set_ylim(-.035*n,1.07*n)
    ax.set_yticks(np.arange(0,n+1,n/8))
    ax.grid(axis="y",color="#e0e4e8",lw=.7)
    ax.axhline(n/2,ls="--",lw=1.3,color="#48545d")
    ax.annotate("50%",(GRID[-1],n/2),xytext=(-1,4),textcoords="offset points",
                ha="right",fontsize=9,color="#38434c",bbox=dict(fc="white",ec="none",pad=.45))
    ax.set_ylabel("Число прогонов")
    ax.tick_params(axis="x",labelbottom=False)
    handles = []
    for i,(case,(label,color,marker,ls)) in enumerate(STYLE.items()):
        k = np.array([rows[case,d][0] for d in GRID])
        support = np.array([rows[case,d][2] < .05 for d in GRID])
        line, = ax.plot(x,k,ls=ls,color=color,marker=marker,ms=5.7,mfc="white",lw=1.9,label=label)
        ax.scatter(x[support],k[support],color=color,marker=marker,s=24,zorder=4)
        handles.append(line)
        # Exact counts stay legible even if several curves coincide.
        for d,count,sig in zip(GRID,k,support):
            table.text(d,i,str(count),ha="center",va="center",fontsize=8.5,
                       color="white" if sig else "#242b32",
                       bbox=dict(boxstyle="round,pad=.26",fc=color if sig else "#f1f3f5",ec="none"))
    ax.legend(handles=handles,loc="upper left",ncols=2,frameon=True,facecolor="white",
              framealpha=.95,edgecolor="none",fontsize=9)
    ax.spines[["right","top","bottom"]].set_visible(False)
    table.set_title("Число стабилизаций · цветная заливка при p < 0,05 после поправки Холма",
                    loc="left",fontsize=10,pad=5)
    table.set_ylim(3.55,-.55)
    table.set_yticks(range(4),[a[0] for a in STYLE.values()])
    for tick,(_,color,_,_) in zip(table.get_yticklabels(),STYLE.values()):
        tick.set_color(color)
        tick.set_fontweight("bold")
    table.set_xticks(x,[f"{d:g}".replace(".",",") for d in GRID])
    table.xaxis.set_minor_locator(NullLocator())
    table.set_xlabel("Глубина рынка, × базовая (логарифмическая шкала)",labelpad=6)
    table.tick_params(axis="both",length=0,pad=4,labelsize=9)
    table.spines[:].set_visible(False)
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=180,facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=HERE/"summary.csv")
    parser.add_argument("--output",type=Path,default=HERE/"h3_depth_factorial.png")
    args = parser.parse_args()
    draw(*read(args.input),args.output)
