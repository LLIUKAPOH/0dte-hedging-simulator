# OpenAI Codex (https://openai.com/codex/).
"""Plot the two prespecified depth profiles and their practical size. OpenAI Codex."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import ScalarFormatter

HERE = Path(__file__).resolve().parent
with (HERE/"bands.csv").open() as src:
    data = [r for r in csv.DictReader(src) if r["cohort"] == "combined"]
fig, axes = plt.subplots(2,2,figsize=(9.4,5.8),sharex=True,layout="constrained")
for j,(hedge,rv,color) in enumerate([(1,1,"#126863"),(3,5,"#735190")]):
    rows = [r for r in data if int(r["hedge"]) == hedge]
    def values(name):
        return np.array([float(r[name]) for r in rows])
    d = values("depth")
    ax = axes[0,j]
    ax.set_title(f"Hedge every {hedge} min · RV every {rv} min",loc="left")
    ax.fill_between(d,100*values("exact_low"),100*values("exact_high"),color=color,alpha=.18)
    ax.plot(d,100*values("probability"),color=color,marker=".",ms=4)
    ax.axhline(50,color="#666666",ls="--",lw=1)
    ax.set_ylim(-4,104)
    ax.set_yticks([0,25,50,75,100])
    ax=axes[1,j]
    ax.axhspan(-.01,.01,color="#e7e9ed")
    ax.axhline(0,color="#666666",lw=.8)
    ax.plot(d,values("delta_mean_pp"),color=color,marker=".",ms=4)
    ax.set_xlabel("Market depth (×)")
    for ax in axes[:,j]:
        ax.set_xscale("log")
        ax.set_xticks([.5,1,2,3,4,6,8,12])
        ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.minorticks_off()
        ax.grid(axis="y",alpha=.15)
        ax.spines[["top","right"]].set_visible(False)
axes[0,0].set_ylabel("Scenarios with lower RV (%)")
axes[1,0].set_ylabel("Mean RV difference (pp)")
fig.suptitle("Positive gamma · 512 paired scenarios",fontsize=14,weight="bold")
fig.savefig(HERE/"depth-bands.png",dpi=170)
