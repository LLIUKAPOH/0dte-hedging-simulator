# OpenAI Codex (https://openai.com/codex/).
"""Plot paired v5 hedge-frequency comparisons from summary.csv. Prepared with OpenAI Codex."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter, NullLocator
import numpy as np


HERE = Path(__file__).resolve().parent
INTERVALS = {
    1: ("#116b75", "o", "1 минута"),
    5: ("#bf5728", "s", "5 минут"),
    15: ("#6b5798", "^", "15 минут"),
}
ALPHA = 0.05


def russian_number(value, _position=None):
    return f"{value:g}".replace("-", "−").replace(".", ",")


def read_series():
    with (HERE / "summary.csv").open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    columns = ("depth", "fraction", "prob_low", "prob_high", "p_holm", "mean_pp", "ci_low", "ci_high")
    series = {}
    for key in ("1-frozen", "5-frozen", "15-frozen", "5-1", "15-1"):
        matched = sorted((r for r in rows if r["contrast"] == key), key=lambda r: float(r["depth"]))
        if not matched:
            raise ValueError(f"No results for {key}")
        values = np.array([[float(r[k]) for k in columns] for r in matched]).T
        if not np.all(np.isfinite(values)) or not np.all(np.diff(values[0]) > 0):
            raise ValueError(f"Invalid or duplicate results for {key}")
        series[key] = dict(zip(columns, values, strict=True))
    common_depths = series["1-frozen"]["depth"]
    for values in series.values():
        np.testing.assert_array_equal(values["depth"], common_depths)
    return series


def draw(series, intervals, control, title, output):
    fig, (fraction_ax, effect_ax) = plt.subplots(1, 2, figsize=(13, 5.7))
    fig.subplots_adjust(left=.08, right=.98, bottom=.25, top=.74, wspace=.21)
    fig.suptitle(title, x=.08, ha="left", y=.95, fontsize=19, fontweight="bold", color="#193f43")
    subtitle = ("Сравнение с хеджем, зафиксированным на открытии" if control == "frozen"
                else "Сравнение с ежеминутным обновлением хеджа")
    fig.text(.08, .853, f"{subtitle}  ·  v5, положительная гамма  ·  256 пар на каждой глубине",
             fontsize=11.4, color="#415256")
    legend = []
    for minutes in intervals:
        data = series[f"{minutes}-{control}"]
        depth, chance, p = data["depth"], data["fraction"]*100, data["p_holm"]
        color, marker, label = INTERVALS[minutes]
        significant = p < ALPHA
        frac_lo, frac_hi = 100*data["prob_low"], 100*data["prob_high"]
        fraction_ax.fill_between(depth, frac_lo, frac_hi, color=color, alpha=.085, linewidth=0)
        fraction_ax.plot(depth, chance, color=color, lw=1.65, marker=marker, ms=4.2,
                         markerfacecolor="white", markeredgecolor=color)
        fraction_ax.scatter(depth[significant], chance[significant], marker=marker, s=19, color=color, zorder=3)
        if control == "frozen" and np.any(significant):
            first = np.flatnonzero(significant)[0]
            fraction_ax.annotate(f"{russian_number(depth[first])}×", xy=(depth[first], chance[first]),
                                 xytext=(-6, 20), textcoords="offset points", ha="right", color=color,
                                 fontsize=9.2, fontweight="bold",
                                 arrowprops={"arrowstyle": "-", "color": color, "linewidth": .8})
        effect_ax.fill_between(depth, data["ci_low"], data["ci_high"], color=color, alpha=.15, linewidth=0)
        effect_ax.plot(depth, data["mean_pp"], color=color, lw=1.75, marker=marker, ms=3.25)
        legend.append(Line2D([], [], label=label, color=color, lw=1.8, marker=marker, ms=5))
    fraction_ax.axhline(50, color="#67645c", lw=1.1, ls="--", zorder=0)
    fraction_ax.set(ylim=(-3,103), yticks=[0,25,50,75,100], ylabel="Доля пар, %")
    fraction_ax.set_title("В скольких парах снизилась RV", fontsize=12.5, fontweight="bold", loc="left", pad=8)
    effect_ax.axhline(0, color="#67645c", lw=1.1, ls="--", zorder=0)
    # Compress the much larger changes at shallow depths, retaining a linear neighbourhood around zero.
    effect_ax.set_yscale("symlog", linthresh=.001, linscale=.70, base=10)
    lo, hi = effect_ax.get_ylim()
    ticks = np.array([-.5,-.1,-.03,-.01,-.003,-.001,0,.001,.003,.01,.03,.1,.5])
    ticks = ticks[(ticks >= lo) & (ticks <= hi)]
    effect_ax.yaxis.set_major_locator(FixedLocator(ticks))
    effect_ax.yaxis.set_major_formatter(FuncFormatter(russian_number))
    effect_ax.yaxis.set_minor_locator(NullLocator())
    effect_ax.set_ylabel("Разность дневной RV, п.п.")
    effect_ax.set_title("Средний эффект обновления хеджа", fontsize=12.5, fontweight="bold", loc="left", pad=8)
    for ax in (fraction_ax, effect_ax):
        ax.set_xscale("log", base=2)
        ax.set_xlim(.46,12.95)
        ax.xaxis.set_major_locator(FixedLocator([.5,.75,1,1.5,2,3,4,6,8,12]))
        ax.xaxis.set_major_formatter(FuncFormatter(russian_number))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.xaxis.set_minor_locator(NullLocator())
        ax.grid(axis="y", color="#d4dedc", lw=.68)
        ax.set_axisbelow(True)
        ax.spines[["top", "left", "right"]].set_visible(False)
        ax.spines["bottom"].set_color("#a5afad")
        ax.tick_params(length=0, labelsize=9.6, pad=4)
        ax.set_xlabel("Глубина, × базовая")
    fig.legend(handles=legend, loc="lower left", bbox_to_anchor=(.074,.102),
               ncols=len(legend), frameon=False, fontsize=10.8, handlelength=2)
    evidence = ("Закрашенная точка — доля выше 50% при p Холма < 0,05." if control == "frozen"
                else "Закрашенная точка — отклонение от 50% в любую сторону при p Холма < 0,05.")
    fig.text(.08, .078, evidence + " Полосы показывают индивидуальные 95%-ные ДИ.",
             fontsize=9.5, color="#405357")
    fig.text(.08, .038, "Справа меньшая RV соответствует отрицательному эффекту. Шкала эффекта линейна от −0,001 до +0,001 п.п. и логарифмическая далее.",
             fontsize=9.1, color="#405357")
    fig.savefig(HERE / output, dpi=180, facecolor="white", bbox_inches="tight", pad_inches=.16)
    plt.close(fig)


if __name__ == "__main__":
    curves = read_series()
    draw(curves, (1, 5, 15), "frozen", "Стабилизация цены при трёх интервалах хеджирования", "vs_frozen.png")
    draw(curves, (5, 15), "1", "Преимущество более редкого хеджирования", "vs_minute.png")
