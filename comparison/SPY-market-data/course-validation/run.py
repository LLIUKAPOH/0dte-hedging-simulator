"""Controlled variants of the frozen v5 market. See PLAN.md for the design.

Prepared with OpenAI Codex (https://openai.com/codex/). The simulator and all
hypothesis tests are imported from the project, without changing their rules.
"""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "v5"))

import market
from experiment import SEEDS as ORIGINAL_SEEDS, write_rows
from inference import holm, paired_mean_test, realized_vols, sign_test
from settings import fitted


YEAR_SEEDS = list(range(87_000_000, 87_000_064))
TEST_SEEDS = list(range(113_700_000, 113_700_064))
VARIANTS = {
    "v5": {},
    "normal_news": {"news_df": None},
    "independent_days": {"daily_phi": 0.0},
    "constant_days": {"daily_log_sd": 0.0},
    "normal_constant": {"news_df": None, "daily_log_sd": 0.0},
}
BATCH_SIZE = 8
DAYS = 252
FIT, VOLATILITY, RESPONSE = fitted()


def simulate(seeds, variant, depth=1.0, sign=-1, dynamic=False):
    result = market.simulate_batch(
        seeds, depth, sign, dynamic, FIT["minute_sigma"],
        seasonality=FIT["seasonality"], news_pass=RESPONSE,
        volatility_model={**VOLATILITY, **VARIANTS[variant]},
    )
    returns = result["returns"]
    if returns.shape != (len(seeds), market.DAYS - 1, 390) or not np.isfinite(returns).all():
        raise ValueError("Invalid simulation length or returns")
    if np.max(result["cash_error"]) > 1e-4 or np.max(result["shares_error"]) > 1e-6:
        raise ArithmeticError("Cash or share conservation failed")
    return result


def annual_batch(job):
    variant, start = job
    seeds = YEAR_SEEDS[start:start + BATCH_SIZE]
    reference = simulate(seeds[:1], variant)
    # Each worker uses a private process. Change only the length of its market.
    original_days = market.DAYS
    try:
        market.DAYS = DAYS + 1
        yearly = simulate(seeds, variant)
    finally:
        market.DAYS = original_days
    for field in ("returns", "volume", "daily_scale"):
        np.testing.assert_allclose(yearly[field][0, :3], reference[field][0], atol=1e-12, rtol=0)
    r = yearly["returns"]
    daily = np.stack((r.sum(axis=2), np.sqrt((r*r).sum(axis=2)),
                      yearly["volume"].sum(axis=2)), axis=-1)
    central = r - r.mean(axis=(1, 2), keepdims=True)
    second = np.square(central)
    minute_k = np.square(second).mean(axis=(1, 2)) / second.mean(axis=(1, 2))**2
    return variant, start, daily, minute_k


def annual_paths():
    paths = np.empty((len(VARIANTS), len(YEAR_SEEDS), DAYS, 3))
    minute_k = np.empty(paths.shape[:2])
    jobs = [(name, start) for name in VARIANTS
            for start in range(0, len(YEAR_SEEDS), BATCH_SIZE)]
    with ProcessPoolExecutor(max_workers=2) as pool:
        for variant, start, daily, kurtosis in pool.map(annual_batch, jobs):
            index = list(VARIANTS).index(variant)
            selection = slice(start, start + len(daily))
            paths[index, selection] = daily
            minute_k[index, selection] = kurtosis
            if start + len(daily) == len(YEAR_SEEDS):
                print(f"Checked 64 annual paths: {variant}", flush=True)

    with np.load(HERE.parent / "daily-stylized-facts/daily.npz") as old:
        np.testing.assert_array_equal(old["seeds"], YEAR_SEEDS)
        np.testing.assert_array_equal(old["gamma"], [0, -1, 1])
        np.testing.assert_array_equal(old["fields"], ["log_return", "rv", "volume"])
        np.testing.assert_allclose(paths[0], old["paths"][0], atol=1e-10, rtol=0)
    if not np.isfinite(paths).all() or not np.isfinite(minute_k).all():
        raise ValueError("Non-finite annual path")
    np.savez_compressed(
        HERE / "controls.npz", variants=list(VARIANTS), seeds=YEAR_SEEDS,
        paths=paths, fields=["log_return", "rv", "volume"], minute_k=minute_k,
    )


def paired_effects(seeds, variant):
    effects = {}
    for depth, sign in ((0.5, -1), (2.0, -1), (1.0, 1)):
        fixed, active = (realized_vols(simulate(seeds, variant, depth, sign, mode)["returns"])
                         for mode in (False, True))
        effects[depth] = {key: active[key] - fixed[key] for key in active}

    def hour_change(depth):
        return effects[depth]["last"] - effects[depth]["previous"]

    return {
        "H1": effects[0.5]["day"] - effects[2.0]["day"],
        "H2": hour_change(0.5) - hour_change(2.0),
        "H3": effects[1.0]["day"],
    }


def hypothesis_checks():
    baseline = paired_effects(ORIGINAL_SEEDS, "v5")
    original = json.loads((ROOT / "v5/results/tests.json").read_text())["tests"]
    labels = {"H1": "H1_day", "H2": "H2_last_hour", "H3": "H3_positive_gamma"}
    tests = {"H1": paired_mean_test, "H2": paired_mean_test, "H3": sign_test}
    for name, field in labels.items():
        result = tests[name](baseline[name])
        for stat in ("effect", "statistic", "p", "ci95"):
            np.testing.assert_allclose(result[stat], original[field][stat], rtol=1e-10, atol=0)

    pairs, results = [], []
    for variant in ("v5", "normal_constant"):
        effects = paired_effects(TEST_SEEDS, variant)
        for index, seed in enumerate(TEST_SEEDS):
            pairs.append(dict(variant=variant, seed=seed,
                              **{name: values[index] for name, values in effects.items()}))
        for name, effect in effects.items():
            results.append(dict(variant=variant, hypothesis=name, **tests[name](effect)))
    for record, p in zip(results, holm([r["p"] for r in results])):
        record.update(p_holm=p, reject=p < 0.05)
    write_rows(HERE / "hedge_pairs.csv", pairs)
    (HERE / "hedge_tests.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    print("Reproduced published H1–H3 and checked six new tests", flush=True)


if __name__ == "__main__":
    if sum(market.AGENTS.values()) != 100 or market.DAYS != 4 or market.MINUTES != 390:
        raise ValueError("Expected the frozen v5 market")
    hypothesis_checks()
    annual_paths()
