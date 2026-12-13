# OpenAI Codex (https://openai.com/codex/).
"""Plot paired impulse responses for both shock signs. Prepared with OpenAI Codex."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
import numpy as np


HERE = Path(__file__).resolve().parent
SIGNS = {"positive": "Положительный импульс", "negative": "Отрицательный импульс"}
RULES = {
    "ordinary": ("Обычная реакция дилеров", "#245068", "-"),
    "filtered": ("С поправкой на свою сделку", "#cb5d36", "--"),
}
FLOOR_PERCENT = 0.001
CUTOFF_PERCENT = 5.0


def load_series():
    with (HERE / "curves.csv").open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    grouped = {}
    for sign in SIGNS:
        for rule in RULES:
            subset = sorted(
                (r for r in rows if r["sign"] == sign and r["rule"] == rule),
                key=lambda r: int(r["lag"]),
            )
            if [int(row["lag"]) for row in subset] != list(range(120)):
                raise ValueError(f"Missing or duplicate lags for {sign}, {rule}")
            values = 100 * np.array([float(row["median_abs_norm"]) for row in subset])
            if not (np.all(np.isfinite(values)) and np.all(values >= 0)):
                raise ValueError(f"Invalid median amplitudes for {sign}, {rule}")
            grouped[sign, rule] = values
    return grouped


def axis_number(value, _position):
    return f"{value:g}".replace(".", ",")


def late_prevalence():
    with np.load(HERE / "paths.npz", allow_pickle=False) as data:
        returns = data["returns"]
        raw_rules = data["rules"].tolist()
        signs = data["signs"].tolist()
    result = {}
    for rule, recorded in [("ordinary", "observed"), ("filtered", "filtered")]:
        series = returns[:, raw_rules.index(recorded)]
        for sign, number in [("positive", 1), ("negative", -1)]:
            excess = series[:, signs.index(number)] - series[:, signs.index(0)]
            normalized = np.abs(excess / excess[:, :1])
            result[sign, rule] = 100 * np.mean(normalized[:, 10:] > CUTOFF_PERCENT / 100, axis=0)
    return result


def main():
    grouped = load_series()
    prevalence = late_prevalence()
    lags = np.arange(120)
    fig, grid = plt.subplots(2, 2, figsize=(11.6, 8.1), sharey="row",
                             gridspec_kw={"height_ratios": [1.55, 1]})
    axes, late_axes = grid
    fig.subplots_adjust(left=0.088, right=0.975, bottom=0.158, top=0.84, wspace=0.08, hspace=0.47)
    fig.suptitle("Затухание отклика после одной новости", x=0.088, y=0.963,
                 ha="left", fontsize=20, fontweight="bold", color="#193944")
    fig.text(0.088, 0.904, "Избыточная минутная доходность относительно парной траектории без импульса",
             fontsize=11, color="#42545b")
    top = max(150.0, max(v.max() for v in grouped.values()) * 1.35)
    tick_values = [10.0 ** exponent for exponent in range(-3, int(np.ceil(np.log10(top))) + 1)
                   if 10.0 ** exponent < top]
    for ax, (sign, title) in zip(axes, SIGNS.items(), strict=True):
        ax.set_title(title, loc="left", pad=10, fontsize=12.5, fontweight="bold")
        for rule, (label, color, style) in RULES.items():
            # Clipping below the display floor affects only the graph.
            display = np.maximum(grouped[sign, rule], FLOOR_PERCENT)
            ax.plot(lags, display, label=label, color=color, linestyle=style, linewidth=2,
                    solid_capstyle="round")
        ax.axhline(CUTOFF_PERCENT, color="#67645c", linestyle=":", linewidth=1.35, label="Уровень 5%")
        # A linear first ten minutes and logarithmic spacing afterwards show both horizons.
        ax.set_xscale("symlog", linthresh=10, base=2, linscale=1)
        ax.set_yscale("log")
        ax.set_xlim(-0.32, 121)
        ax.set_ylim(FLOOR_PERCENT / 1.12, top)
        ax.xaxis.set_major_locator(FixedLocator([0, 3, 6, 10, 20, 40, 80, 119]))
        ax.yaxis.set_major_locator(FixedLocator(tick_values))
        ax.xaxis.set_major_formatter(FuncFormatter(axis_number))
        ax.yaxis.set_major_formatter(FuncFormatter(axis_number))
        ax.xaxis.set_minor_locator(NullLocator())
        ax.yaxis.set_minor_locator(NullLocator())
        ax.set_xlabel("Минуты после импульса")
        ax.grid(axis="y", color="#dbe2e0", linewidth=0.75)
        ax.tick_params(length=0, labelsize=9, pad=4)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#a5afad")
    axes[0].set_ylabel("Медианный модуль отклика, % от начального")
    late_top = max(15, np.ceil(max(a.max() for a in prevalence.values()) / 5) * 5)
    for ax, sign in zip(late_axes, SIGNS, strict=True):
        for rule, (_, color, style) in RULES.items():
            ax.plot(lags[10:], prevalence[sign, rule], color=color, linestyle=style, linewidth=1.8)
        ax.set(xlim=(9.8, 120), ylim=(-0.45, late_top + 0.5), xticks=[10, 30, 60, 90, 119],
               yticks=np.arange(0, late_top + 1, 5), xlabel="Минуты после импульса")
        ax.set_title("Превышения порога после 10-й минуты", loc="left", fontsize=10.5)
        ax.grid(axis="y", color="#dbe2e0", linewidth=0.75)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#a5afad")
        ax.tick_params(length=0, labelsize=9, pad=4)
    late_axes[0].set_ylabel("Прогоны выше порога 5%, %")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(0.08, 0.052),
               frameon=False, ncol=3, fontsize=10)
    fig.text(0.088, 0.032, "На верхнем графике первые 10 минут показаны на линейной шкале, далее — на логарифмической. "
             "Все значения ниже 0,001% показаны на уровне 0,001%.", fontsize=8.5, color="#42545b")
    fig.savefig(HERE / "impulse_decay.png", dpi=190, bbox_inches="tight", pad_inches=0.17)
    plt.close(fig)


if __name__ == "__main__":
    main()
