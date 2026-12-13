"""Build the English report figures and the standalone depth explorer.

Prepared with OpenAI Codex (https://openai.com/codex/).
Run with the v5 environment from any directory. The four original figure
scripts supply the data selection, calculations, plot design and filenames.
The interactive explorer reuses the full embedded results, without rerunning
the simulator or requiring access to the repository in a browser.
"""
from pathlib import Path
import json
import re
import runpy
from unittest.mock import patch

import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure
from matplotlib.text import Text
from matplotlib.ticker import FuncFormatter

# Localized text for the Russian edition of the report.
import json as _json
RU = _json.loads((Path(__file__).resolve().parents[2] / "Report.ru.json").read_text(encoding="utf-8"))

CODE = Path(__file__).resolve().parent
REPORT = CODE.parents[1]
EN = REPORT / "figures/en"
SOURCE = REPORT.parent / "comparison/hedge-frequency-and-rv/h3-rv-depth/Depth and hedging.html"
CYRILLIC = re.compile(r"[\u0400-\u04ff]")
PLOT_LABELS = {
    RU["market_depth_d"]: "Market depth D (×)",
    RU["full_day"]: "Full day",
    RU["final_hour_minus_preceding_hour"]: "Final hour minus preceding hour",
    RU["hedging_effect_pp"]: "Hedging effect (pp)",
    RU["pairs_with_lower_rv"]: "Pairs with lower RV (%)",
    RU["long_gamma"]: "Long gamma",
    RU["short_gamma"]: "Short gamma",
    RU["market_depth"]: "Market depth (×)",
    RU["mean_absolute_price_gap"]: "Mean absolute price gap (%)",
    RU["label_95_ci_for_the_mean"]: "95% CI for the mean",
    RU["mean_across_256_scenarios"]: "Mean across 256 scenarios",
    RU["minutes_since_the_hedge_freeze_began"]: "Minutes since the hedge freeze began",
    RU["baseline_v5"]: "Baseline v5",
    RU["depth_falls_after_a_large_price_move"]: "Depth falls after\na large price move",
    RU["five_strikes"]: "Five strikes",
    RU["five_strikes_with_matched_opening_gamma"]: "Five strikes with matched\nopening gamma",
    RU["price_limits_and_spreads"]: "Price limit and spread",
    RU["h1_full_day_effect"]: "H1 · Full-day effect",
    RU["h2_change_in_the_final_hour"]: "H2 · Change in the final hour",
    RU["rv_contrast_pp"]: "RV contrast (pp)",
    RU["daily_returns"]: "Daily returns",
    RU["absolute_daily_returns"]: "Absolute daily returns",
    RU["v5_mean"]: "v5 mean",
    RU["v5_10th_90th_percentiles"]: "v5 10th–90th percentiles",
    RU["all_dealers_trade_together"]: "All dealers trade together",
    RU["dealer_groups_trade_at_staggered_times"]: "Dealer groups trade at staggered times",
    **{f"{i}{RU['minute_suffix']}": f"{i} min" for i in (1, 3, 5, 15)},
}


def label(value):
    """Localize axis, tick, legend and annotation text before export."""
    value = PLOT_LABELS.get(value, value)
    if CYRILLIC.search(value):
        raise ValueError(f"Missing translation for figure label {value!r}")
    return re.sub(r"(?<=\d),(?=\d)", ".", value)


def figures():
    EN.mkdir(parents=True, exist_ok=True)
    save = Figure.savefig

    def save_english(fig, destination, *args, **kwargs):
        # Reapply numerical formatting on each draw, including tight SVG exports.
        for ax in fig.axes:
            for axis in (ax.xaxis, ax.yaxis):
                original = axis.get_major_formatter()
                if isinstance(original, FuncFormatter):
                    axis.set_major_formatter(FuncFormatter(
                        lambda x, pos, fmt=original: label(fmt(x, pos))
                    ))
        for item in fig.findobj(match=Text):
            item.set_text(label(item.get_text()))
        dest = EN / Path(destination).name
        if dest.name == "replication.svg":
            # Keep the v5 threshold label below the dashed 50% reference line.
            for note in fig.axes[0].texts:
                x, y = note.get_position()
                if y < 0:
                    note.set_position((x, y - 11))
        elif dest.name == "market-acf.svg":
            fig.subplots_adjust(left=.103, bottom=.34)
            fig.axes[0].set_ylabel("Autocorrelation", fontsize=9)
            fig.text(.51, .141, "Lag (trading days)", ha="center", fontsize=9)
        elif dest.name == "hedge-timing.svg":
            fig.subplots_adjust(bottom=.347)
            fig.text(.51, .142, "Mean difference in daily RV (pp)", ha="center", fontsize=9)
        elif dest.name == "rolling-freeze.png":
            fig.tight_layout()
        save(fig, dest, *args, **kwargs)

    # Redirect only the drawing scripts' exports. Each uses its own style defaults.
    with patch.object(Figure, "savefig", save_english):
        for script in ("figures.py", "figures_price.py", "figures_robustness.py", "figures_validation.py"):
            with matplotlib.rc_context():
                runpy.run_path(str(CODE / script), run_name="__main__")


def explorer():
    before, data_and_after = SOURCE.read_text(encoding="utf-8").split("const data=", maxsplit=1)
    payload, after = data_and_after.split(";\n", maxsplit=1)
    data = json.loads(payload)
    if [len(data[key]) for key in ("depths", "fresh", "signed", "reference")] != [40, 2560, 1280, 360]:
        raise ValueError("The depth grid changed. Review the test families before publishing.")
    ui = before + "const data=__PAYLOAD__;\n" + after
    if CYRILLIC.search(ui):
        raise ValueError("Untranslated interface text in the depth explorer")
    (REPORT / "H3-depth.html").write_text(ui.replace("__PAYLOAD__", payload), encoding="utf-8")


if __name__ == "__main__":
    figures()
    explorer()
