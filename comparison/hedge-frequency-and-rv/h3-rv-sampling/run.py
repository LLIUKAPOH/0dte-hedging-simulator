# OpenAI Codex (https://openai.com/codex/).
"""Cross hedge schedules with RV sampling intervals on the frozen v5 market. Prepared with OpenAI Codex."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
FREQUENCY = HERE.parent / "h3-frequency"
V5 = HERE.parents[2] / "v5"
sys.path[:0] = [str(FREQUENCY), str(V5)]
from market_frequency import MINUTES, simulate_batch
from settings import fitted

STEPS = (1, 5, 15)
SCHEDULES = ("frozen", "1", "5", "15")
COHORTS = {"original_64": range(20261122, 20261186), "frequency_256": range(45000000, 45000256)}


def daily_rv(returns, step):
    """Session-open aligned nonoverlapping log returns, one RV per seed and day."""
    r = np.asarray(returns)
    if r.ndim != 3 or r.shape[-1] != MINUTES or step not in STEPS:
        raise ValueError("Expected complete 390-minute sessions and step 1, 5 or 15")
    blocks = r.reshape(*r.shape[:2], MINUTES // step, step)
    block_returns = blocks.sum(axis=-1)
    return 100 * np.sqrt(np.square(block_returns).sum(axis=-1))


def minute_reference(cohort):
    if cohort == "frequency_256":
        with (FREQUENCY / "raw.csv").open(newline="") as src:
            return {(int(row["seed"]), schedule): float(row["rv_" + schedule])
                    for row in csv.DictReader(src) for schedule in SCHEDULES}
    with (V5 / "results" / "replications.csv").open(newline="") as src:
        return {(int(row["seed"]), "1" if int(row["dynamic"]) else "frozen"): float(row["day"])
                for row in csv.DictReader(src) if float(row["depth"]) == 1 and int(row["gamma"]) == 1}


def simulate(cohort):
    seeds = COHORTS[cohort]
    reference = minute_reference(cohort)
    ref_schedules = SCHEDULES if cohort == "frequency_256" else ("frozen", "1")
    if set(reference) != {(s, k) for s in seeds for k in ref_schedules}:
        raise ValueError(f"Incomplete minute RV reference for {cohort}")
    fit, model, news_pass = fitted()
    params = dict(depth=1., gamma_sign=1, minute_sigma=fit["minute_sigma"],
                  seasonality=fit["seasonality"], volatility_model=model, news_pass=news_pass)
    rows = []
    for first in range(0, len(seeds), 64):
        block = seeds[first:first+64]
        for schedule in SCHEDULES:
            update = schedule != "frozen"
            interval = int(schedule) if update else 1
            result = simulate_batch(block, rebalance=update, hedge_every=interval, **params)
            if not np.isfinite(result["returns"]).all():
                raise ValueError("Nonfinite return")
            if result["cash_error"].max() > 1e-4 or result["shares_error"].max() > 1e-6:
                raise ArithmeticError("Auction ledger mismatch")
            inactive = np.arange(MINUTES) % interval != 0 if update else np.ones(MINUTES, dtype=bool)
            if result["hedge_flow"][:, :, inactive].any():
                raise ArithmeticError("Hedge outside schedule")
            for step in STEPS:
                days = daily_rv(result["returns"], step)
                means = days.mean(axis=1)
                if step == 1 and schedule in ref_schedules:
                    np.testing.assert_allclose(means, [reference[s, schedule] for s in block], rtol=0, atol=1e-13)
                for seed, sessions, mean in zip(block, days, means, strict=True):
                    rows.append(dict(cohort=cohort, seed=seed, hedge=schedule, rv_minutes=step,
                                     day1=sessions[0], day2=sessions[1], day3=sessions[2], mean_rv=mean))
    return rows


def summarize(rows):
    results = []
    for cohort, seeds in COHORTS.items():
        panel = {(r["seed"], r["hedge"], r["rv_minutes"]): (r["day1"], r["day2"], r["day3"])
                 for r in rows if r["cohort"] == cohort}
        expected = {(s, h, k) for s in seeds for h in SCHEDULES for k in STEPS}
        if panel.keys() != expected or len(panel) != sum(r["cohort"] == cohort for r in rows):
            raise ValueError("Unexpected seed panel")
        draws = np.random.default_rng(20261122).integers(len(seeds), size=(20000, len(seeds)))
        for schedule in SCHEDULES[1:]:
            for step in STEPS:
                frozen = np.array([panel[s, "frozen", step] for s in seeds])
                active = np.array([panel[s, schedule, step] for s in seeds])
                diff = active.mean(axis=1) - frozen.mean(axis=1)
                lo, hi = np.quantile(diff[draws].mean(axis=1), [.025, .975])
                results.append(dict(cohort=cohort, hedge=schedule, rv_minutes=step, n=len(seeds),
                                    wins=int((diff < 0).sum()), ties=int((diff == 0).sum()),
                                    mean_pp=diff.mean(), lo95_pp=lo, hi95_pp=hi,
                                    days_lower=int((active < frozen).sum()),
                                    seeds_any_day_lower=int((active < frozen).any(axis=1).sum())))
    return results


def save(path, rows):
    with path.open("w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    output = parser.parse_args().output
    rows = [row for cohort in COHORTS for row in simulate(cohort)]
    summary = summarize(rows)
    output.mkdir(parents=True, exist_ok=True)
    save(output / "raw.csv", rows)
    save(output / "summary.csv", summary)
