"""Comparison of H1–H3 across dealer call positions. See PLAN.md.

Prepared with OpenAI Codex (https://openai.com/codex/).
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
from experiment import SEEDS as ORIGINAL
from inference import holm, paired_mean_test, realized_vols, sign_test
from settings import fitted

AMOUNTS = (325., 487.5, 650., 812.5, 975., 1300.)
PANELS = {"A": range(113710000, 113710128), "B": range(113730000, 113730128)}
MARKETS = (("thin", .5, -1), ("deep", 2., -1), ("long", 1., 1))
FIT, VOL, RESPONSE = fitted()


def read(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write(name, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sample(seeds, amount, controls, audit):
    """Return scalar window RVs and contrasts per scenario, restoring v5 settings."""
    measurements = {}
    original_size = market.OPTION_UNITS
    try:
        market.OPTION_UNITS = amount
        for group, depth, gamma in MARKETS:
            for mode, active in (("fixed", False), ("active", True)):
                result = market.simulate_batch(
                    seeds, depth, gamma, active, FIT["minute_sigma"],
                    seasonality=FIT["seasonality"], volatility_model=VOL, news_pass=RESPONSE)
                x = result["returns"]
                if x.shape != (len(seeds), 3, 390) or not np.isfinite(x).all():
                    raise ValueError("Invalid return block")
                for name, tolerance in (("shares_error", 1e-6), ("cash_error", 1e-4)):
                    err = float(np.max(np.abs(result[name])))
                    if not err < tolerance:
                        raise ArithmeticError(name)
                    audit[name] = max(audit.get(name, 0.), err)
                flow = np.abs(result["hedge_flow"]).sum(axis=(1, 2))
                if active:
                    if not (flow > 0).all():
                        raise ValueError("Missing hedging demand")
                else:
                    np.testing.assert_array_equal(flow, np.zeros(len(seeds)))
                    np.testing.assert_array_equal(controls.setdefault(group, x), x)
                for window, rv in realized_vols(x).items():
                    measurements[f"{group}_{mode}_{window}"] = rv
    finally:
        market.OPTION_UNITS = original_size

    def effect(group, window):
        return measurements[f"{group}_active_{window}"] - measurements[f"{group}_fixed_{window}"]

    def hour_shift(group):
        return effect(group, "last") - effect(group, "previous")

    measurements["H1"] = effect("thin", "day") - effect("deep", "day")
    measurements["H2"] = hour_shift("thin") - hour_shift("deep")
    measurements["H3_delta"] = effect("long", "day")
    return measurements


def validate_baseline(audit):
    if (market.OPTION_UNITS, market.DAYS, market.MINUTES, sum(market.AGENTS.values())) != (650, 4, 390, 100):
        raise ValueError("Expected unmodified v5")
    rv = sample(ORIGINAL, 650., {}, audit)
    raw = {(int(r["seed"]), float(r["depth"]), int(r["gamma"]), int(r["dynamic"])): r
           for r in read(V5 / "results/replications.csv")}
    count = 0
    for group, depth, gamma in MARKETS:
        for flag, mode in enumerate(("fixed", "active")):
            for window in ("day", "last", "previous"):
                ref = [float(raw[i, depth, gamma, flag][window]) for i in ORIGINAL]
                np.testing.assert_allclose(rv[f"{group}_{mode}_{window}"], ref, rtol=0, atol=1e-12)
                count += len(ref)
    audit["baseline_window_values_checked"] = count


def test(panel, amount, hypothesis, vector):
    binary = hypothesis == "H3"
    r = (sign_test if binary else paired_mean_test)(vector)
    row = dict(panel=panel, units_abs=amount, signed_units=amount if binary else -amount,
               scale=amount / 650., hypothesis=hypothesis, n=r["n"], ties=r.get("ties", 0),
               estimate=r["effect"], unit="fraction" if binary else "volatility_pp",
               ci_low=r["ci95"][0], ci_high=r["ci95"][1], statistic=r["statistic"],
               statistic_type="reductions" if binary else "t", df="" if binary else r["n"]-1,
               p=r["p"], mean_delta_pp=vector.mean(), median_delta_pp=np.median(vector),
               skewness="", tukey_outliers="", boot_low="", boot_high="", loo_min="", loo_max="")
    if not binary:
        loo = (vector.sum()-vector)/(len(vector)-1)
        row.update(skewness=r["skewness"], tukey_outliers=r["outside_tukey_fences"],
                   boot_low=r["bootstrap_ci95"][0], boot_high=r["bootstrap_ci95"][1],
                   loo_min=loo.min(), loo_max=loo.max())
    return row


def main():
    audit, pairs, tests = {}, [], []
    validate_baseline(audit)
    previous = {(int(r["seed"]), -float(r["signed_units"])): float(r["H1"])
                for r in read(HERE.parent / "h1-position-size/pairs.csv")}
    if len(previous) != 640:
        raise ValueError("Expected all 640 earlier H1 contrasts")
    for panel, seeds in PANELS.items():
        controls = {}
        for amount in AMOUNTS:
            values = sample(seeds, amount, controls, audit)
            if panel == "A" and amount != 812.5:
                np.testing.assert_allclose(values["H1"], [previous.pop((s, amount)) for s in seeds],
                                           rtol=0, atol=1e-12)
            for j, seed in enumerate(seeds):
                pairs.append(dict(panel=panel, units_abs=amount, seed=seed,
                                  **{k: v[j] for k, v in values.items()}))
            for label, key in (("H1", "H1"), ("H2", "H2"), ("H3", "H3_delta")):
                tests.append(test(panel, amount, label, values[key]))
            print(f"Panel {panel}, |n|={amount:g}, {len(seeds)} scenarios", flush=True)
    if previous or len(tests) != 36 or len(pairs) != 1536 or market.OPTION_UNITS != 650:
        raise ValueError("Unmatched rows or changed settings")
    for row, adj in zip(tests, holm([s["p"] for s in tests]), strict=True):
        row.update(p_holm=adj, reject=adj < .05)
    audit.update(earlier_h1_pairs_checked=640, paired_rows=len(pairs), tests=len(tests),
                 seeds_per_panel=128, minutes_retained=1170, fixed_returns_match=True)
    write("pairs.csv", pairs)
    write("summary.csv", tests)
    (HERE / "checks.json").write_text(json.dumps(audit, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
