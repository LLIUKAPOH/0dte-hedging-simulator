"""Position-size sensitivity for H1 in the original v5 market.

See PLAN.md. Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""
import csv
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
V5 = HERE.parents[2] / "v5"
sys.path.insert(0, str(V5))
import market
from experiment import SEEDS as ORIGINAL_SEEDS, write_rows
from inference import holm, paired_mean_test, realized_vols
from settings import fitted

SCALES = (.5, .75, 1.0, 1.5, 2.0)
SEEDS = list(range(113_710_000, 113_710_128))
BASE_SIZE = market.OPTION_UNITS


def effects(seeds, scale, fixed_reference):
    fit, vol, response = fitted()
    rv = {}
    old_size = market.OPTION_UNITS
    try:
        market.OPTION_UNITS = BASE_SIZE * scale
        for name, depth in [("thin", .5), ("deep", 2.)]:
            for strategy, enabled in [("fixed", False), ("active", True)]:
                result = market.simulate_batch(
                    seeds, depth, -1, enabled, fit["minute_sigma"],
                    seasonality=fit["seasonality"], volatility_model=vol, news_pass=response)
                x = result["returns"]
                if x.shape != (len(seeds), 3, 390) or not np.isfinite(x).all():
                    raise ArithmeticError("Invalid return series")
                if np.max(result["shares_error"]) > 1e-6 or np.max(result["cash_error"]) > 1e-4:
                    raise ArithmeticError("Accounting mismatch")
                volume = np.abs(result["hedge_flow"]).sum(axis=(1, 2))
                if enabled:
                    if not np.all(volume > 0):
                        raise ValueError("Missing active hedge orders")
                else:
                    np.testing.assert_array_equal(volume, np.zeros(len(seeds)))
                    np.testing.assert_array_equal(fixed_reference.setdefault(depth, x), x)
                rv[f"{name}_{strategy}"] = realized_vols(x)["day"]
            rv[f"{name}_effect"] = rv[f"{name}_active"] - rv[f"{name}_fixed"]
    finally:
        market.OPTION_UNITS = old_size
    rv["H1"] = rv["thin_effect"] - rv["deep_effect"]
    return rv


def validate():
    if BASE_SIZE != 650 or sum(market.AGENTS.values()) != 100 or market.DAYS != 4:
        raise ValueError("This sensitivity is defined for v5")
    rv = effects(ORIGINAL_SEEDS, 1, {})
    baseline = json.loads((V5 / "results/tests.json").read_text())["tests"]["H1_day"]
    np.testing.assert_allclose(rv["H1"].mean(), baseline["effect"], rtol=1e-12)
    with (V5 / "results/replications.csv").open(newline="") as file:
        records = {(int(r["seed"]), float(r["depth"]), int(r["dynamic"])): float(r["day"])
                   for r in csv.DictReader(file) if int(r["gamma"]) == -1}
    for name, depth in [("thin", .5), ("deep", 2.)]:
        for mode, flag in [("fixed", 0), ("active", 1)]:
            np.testing.assert_allclose(rv[f"{name}_{mode}"],
                                       [records[seed, depth, flag] for seed in ORIGINAL_SEEDS],
                                       atol=1e-12, rtol=0)


def run():
    validate()
    rows, summary, reference = [], [], {}
    for scale in SCALES:
        rv = effects(SEEDS, scale, reference)
        result = paired_mean_test(rv["H1"])
        for i, seed in enumerate(SEEDS):
            rows.append(dict(seed=seed, scale=scale, signed_units=-scale*BASE_SIZE,
                             **{name: x[i] for name, x in rv.items()}))
        summary.append(dict(scale=scale, signed_units=-scale*BASE_SIZE, n=len(SEEDS),
                            effect_05=rv["thin_effect"].mean(), effect_2=rv["deep_effect"].mean(),
                            h1=result["effect"], ci_low=result["ci95"][0], ci_high=result["ci95"][1],
                            t=result["statistic"], df=len(SEEDS)-1, p=result["p"],
                            skewness=result["skewness"], tukey=result["outside_tukey_fences"],
                            boot_low=result["bootstrap_ci95"][0], boot_high=result["bootstrap_ci95"][1]))
    for r, adjusted in zip(summary, holm([r["p"] for r in summary])):
        r.update(p_holm=adjusted, reject=adjusted < .05)
    write_rows(HERE / "pairs.csv", rows)
    write_rows(HERE / "summary.csv", summary)
    print(f"Verified baseline. Saved {len(rows)} paired contrasts for {len(SEEDS)} independent seeds.")


if __name__ == "__main__":
    run()
