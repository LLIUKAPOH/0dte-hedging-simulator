# OpenAI Codex (https://openai.com/codex/).
"""Draw version-specific H3 replications on the two local depth grids. OpenAI Codex."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np


HERE = Path(__file__).resolve().parent
OLD_ANCHOR = {"v4": 1.75, "v5": 6.}
ZOOM = {"v4": (1.20,2.05), "v5": (3.,6.50)}
COLORS = {"v4": "#186a86", "v5": "#a34127"}


def ru(x, _=None):
    return f"{x:g}"


def load(path):
    values = {v: {} for v in OLD_ANCHOR}
    with path.open(encoding="utf-8-sig",newline="") as src:
        for row in csv.DictReader(src):
            v, d = row["version"], float(row["depth"])
            n, k = int(row["n"]), int(row["stabilized"])
            frac, lo, hi, p = (float(row[f]) for f in ("fraction","ci_low","ci_high","p_holm"))
            if (v not in values or d in values[v] or not np.isfinite(d) or d <= 0 or not 0 <= k <= n
                    or n <= 0 or not 0 <= lo <= frac <= hi <= 1 or not 0 <= p <= 1
                    or not np.isclose(frac, k/n)):
                raise ValueError(f"Invalid summary row in {path}: {v} at {d}")
            values[v][d] = (frac, lo, hi, p, n)
    if not all(values.values()):
        raise ValueError(f"Both v4 and v5 are required in {path}")
    return values


def draw(values,previous,output):
    fig,axes = plt.subplots(1,2,figsize=(12,5.1))
    fig.subplots_adjust(left=.07,right=.985,bottom=.235,top=.82,wspace=.20)
    fig.suptitle("Market depth and frequency of stabilization with positive gamma",fontsize=15,fontweight="bold",y=.975)
    old_points_plotted = False
    for ax,(version,series) in zip(axes,values.items()):
        left,right = ZOOM[version]
        supported = [d for d,s in series.items() if s[3] < .05]
        if supported:
            first = min(supported)
            left,right = min(left,first),max(right,first)
        x = np.array(sorted(d for d in series if left <= d <= right))
        if not len(x):
            raise ValueError(f"No observations in the local grid for {version}")
        frac,lo,hi,p,n = np.array([series[d] for d in x]).T
        y = 100*frac
        color,anchor = COLORS[version],OLD_ANCHOR[version]
        x0,x1 = min(x[0],anchor),max(x[-1],anchor)
        pad = max(.04*(x1-x0),.01*x0)
        ax.set_xlim(max(x0/2,x0-pad),x1+pad)
        ax.axvline(anchor,color="#7a677e",ls=(0,(3,3)),lw=1.1)
        ax.axhline(50,color="#4e545c",ls=":",lw=1.15)
        ax.errorbar(x,y,yerr=[100*(frac-lo),100*(hi-frac)],fmt="none",
                    ecolor=color,alpha=.62,lw=1.15,capsize=2.4)
        ax.plot(x,y,color=color,lw=1.4,marker="o",mfc="white",ms=5.3)
        significant = np.flatnonzero(p < .05)
        if len(significant):
            ax.scatter(x[significant],y[significant],s=19,color=color,zorder=4)
        extra_y = []
        if previous is not None:
            pts = [(d,100*s[0]) for d,s in previous[version].items() if x0 <= d <= x1]
            if pts:
                ox,oy = zip(*pts)
                ax.scatter(ox,oy,marker="x",s=39,color="#322e33",linewidths=1.2,zorder=5)
                extra_y = list(oy)
                old_points_plotted = True
        y0 = max(0,min(45.,100*lo.min(),*extra_y)-4)
        y1 = min(100,max(55.,100*hi.max(),*extra_y)+9)
        ax.set_ylim(y0,y1)
        if len(significant):
            i = significant[0]
            align_right = x[i] > (x0+x1)/2
            up = y[i] < y0+.72*(y1-y0)
            ax.annotate(f"First Holm-adjusted p < 0.05\nD = {ru(x[i])}, share {ru(round(y[i],1))}%",
                        xy=(x[i],y[i]),xytext=(-9 if align_right else 9,32 if up else -32),
                        textcoords="offset points",ha="right" if align_right else "left",va="center",
                        fontsize=8,color=color,bbox=dict(fc="white",ec="none",alpha=.9,pad=2),
                        arrowprops=dict(arrowstyle="-",color=color,lw=.85),zorder=6)
        else:
            ax.text(.02,.97,"All Holm-adjusted p-values ≥ 0.05",transform=ax.transAxes,
                    va="top",fontsize=8,color=color)
        sample = str(int(n[0])) if len(set(n))==1 else f"{int(n.min())}–{int(n.max())}"
        ax.set_title(f"{version}   ·   {sample} runs   ·   previous reference D = {ru(anchor)}",loc="left",fontsize=10.5,fontweight="bold")
        if len(x)<=9:
            ax.set_xticks(sorted(set(x)|{anchor}))
        else:
            ax.xaxis.set_major_locator(MaxNLocator(nbins=8))
        ax.xaxis.set_major_formatter(FuncFormatter(ru))
        ax.yaxis.set_major_formatter(FuncFormatter(ru))
        ax.set_xlabel("Market depth (× baseline)")
        ax.set_ylabel("Pairs with lower RV (%)")
        ax.grid(axis="y",color="#e1e4e6",lw=.6)
        ax.spines[["top","right"]].set_visible(False)
    handles = [Line2D([],[],ls="",marker="o",mfc="#414852",color="#414852",label="Filled markers indicate Holm-adjusted p < 0.05"),
               Line2D([],[],ls="--",color="#7a677e",label="First significant depth in earlier runs")]
    if old_points_plotted:
        handles.append(Line2D([],[],ls="",marker="x",color="#322e33",label="Previous 64 runs"))
    fig.legend(handles=handles,loc="lower center",bbox_to_anchor=(.5,.065),ncols=len(handles),frameon=False,fontsize=8.5)
    fig.text(.5,.034,"Whiskers show pointwise 95% confidence intervals. The dashed line marks 50%.",
             ha="center",fontsize=8.7,color="#434a53")
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=175,facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=None)
    parser.add_argument("--output",type=Path,default=HERE/"h3_depth_replication.png")
    parser.add_argument("--previous",type=Path,default=HERE.parent/"h3-depth"/"summary.csv")
    parser.add_argument("--no-previous",action="store_true",help="Hide the earlier 64-seed points")
    args = parser.parse_args()
    earlier = None if args.no_previous or not args.previous.is_file() else load(args.previous)
    default_summary = HERE/"summary.csv" if (HERE/"summary.csv").is_file() else HERE/"results"/"summary.csv"
    draw(load(args.input or default_summary),earlier,args.output)
