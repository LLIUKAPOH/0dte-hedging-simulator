# OpenAI Codex (https://openai.com/codex/).
"""Exploratory H2 hedge-clock control using the frozen v5 inputs. Prepared with OpenAI Codex."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
V5 = HERE.parents[2] / "v5"
sys.path[:0] = [str(V5), str(HERE.parents[1] / "hedge-frequency-and-rv/h3-frequency")]
from experiment import SEEDS, write_rows
from inference import mean_interval, realized_vols
from market_frequency import simulate_batch
from settings import fitted


def run(output):
    fit, model, news_pass = fitted()
    with (V5 / "results/replications.csv").open(newline="") as source:
        archived = {(int(row["seed"]), float(row["depth"]), int(row["dynamic"])): float(row["hour_change"])
                    for row in csv.DictReader(source) if row["gamma"] == "-1"}
    by_depth = {}
    for depth in (.5, 2.):
        changes = {}
        for mode, dynamic, floor in (("fixed", False, 1), ("ordinary", True, 1), ("floor_120", True, 120)):
            batch = simulate_batch(SEEDS, depth, -1, dynamic, fit["minute_sigma"],
                                   seasonality=fit["seasonality"], volatility_model=model,
                                   news_pass=news_pass, hedge_clock_floor=floor)
            if max(batch["cash_error"]) > 1e-4 or max(batch["shares_error"]) > 1e-6:
                raise ArithmeticError("Unbalanced ledger")
            rv = realized_vols(batch["returns"])
            changes[mode] = rv["last"] - rv["previous"]
            if floor == 1:
                np.testing.assert_array_equal(changes[mode], [archived[s, depth, int(dynamic)] for s in SEEDS])
        by_depth[depth] = {mode: changes[mode] - changes["fixed"] for mode in ("ordinary", "floor_120")}

    effects = {mode: by_depth[.5][mode] - by_depth[2.][mode] for mode in ("ordinary", "floor_120")}
    effects["ordinary_minus_floor"] = effects["ordinary"] - effects["floor_120"]
    output.mkdir(parents=True, exist_ok=True)
    write_rows(output / "per_seed.csv", [dict(seed=seed, **{k: x[i] for k, x in effects.items()})
                                        for i, seed in enumerate(SEEDS)])
    summary = []
    for mode, values in effects.items():
        mean, low, high = mean_interval(values)
        summary.append(dict(contrast=mode, n=len(SEEDS), mean_pp=mean, ci95_low=low, ci95_high=high))
    write_rows(output / "summary.csv", summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    run(parser.parse_args().output)
