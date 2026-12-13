# OpenAI Codex (https://openai.com/codex/).
"""Independent, matched three-minute dealer clocks. Generated with OpenAI Codex."""
import csv
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

HERE = Path(__file__).resolve().parent
CLOCKS = HERE.parent / "h3-clock-checks"
sys.path.insert(0, str(CLOCKS))
from mechanism_market import MINUTES, dealer_phases, simulate_batch
from phase_replication import FRESH, OLD, driver, mean_session_rv

sys.path.insert(0, str(HERE.parents[1] / "depth-and-news/h3-depth-replication"))
from design import SEEDS as DEPTH_SEEDS

SEEDS = tuple(range(47_000_000, 47_000_256))
SIGNS = (-1, 1)
STEPS = (3, 5)
COVERAGES = ("full", "equal")
MODES = ("frozen", "sync", "stagger")
HEDGE_INTERVAL = 3
HEADER = ["seed", "gamma", "rv_minutes", "coverage", "offset", *MODES]


def run_mode(seeds, mode, params):
    active = mode != "frozen"
    batch = simulate_batch(seeds, rebalance=active, hedge_every=HEDGE_INTERVAL,
                           staggered=mode == "stagger", **params)
    for key in ("returns", "cash_error", "shares_error"):
        if not np.isfinite(batch[key]).all():
            raise ValueError(f"Nonfinite {key} in {mode}")
    if batch["cash_error"].max() > 1e-4 or batch["shares_error"].max() > 1e-6:
        raise ArithmeticError("Auction ledger imbalance")
    if mode != "stagger":
        inactive = np.arange(MINUTES) % HEDGE_INTERVAL != 0 if active else np.ones(MINUTES, dtype=bool)
        if batch["hedge_flow"][:, :, inactive].any():
            raise ArithmeticError("Trade outside dealer schedule")
    if batch["returns"].shape != (len(seeds), 3, MINUTES):
        raise ValueError("Incomplete sessions")
    return batch["returns"]


def measurements(returns):
    rv = {}
    for k in STEPS:
        for coverage in COVERAGES:
            phases = [mean_session_rv(returns, k, off, coverage) for off in range(k)]
            for off, values in enumerate(phases):
                rv[k, coverage, str(off)] = values
            rv[k, coverage, "pooled"] = np.mean(phases, axis=0)
    return rv


def validate_design(params):
    old_range = range(20261122, 20261186)
    if set(SEEDS).intersection(set(old_range).union(DEPTH_SEEDS, OLD, FRESH)):
        raise ValueError("Overlap with an earlier seed cohort")
    assigned = dealer_phases(SEEDS, HEDGE_INTERVAL)
    counts = np.stack([(assigned == off).sum(axis=1) for off in range(HEDGE_INTERVAL)], axis=1)
    if set(counts.ravel()) != {6, 7}:
        raise ValueError("Unbalanced dealer phases")
    if not np.all(np.bincount(np.arange(MINUTES) % HEDGE_INTERVAL)[assigned] == 130):
        raise ValueError("Unexpected number of hedge opportunities")

    # Verify frozen/synchronous outputs directly against both signs in the old panel.
    seeds = OLD[:3]
    old = {}
    with (HERE.parent / "h3-signed-rv-depth/raw.csv").open() as src:
        for r in csv.DictReader(src):
            seed, k = int(r["seed"]), int(r["rv_minutes"])
            if seed in seeds and float(r["depth"]) == 1 and k in STEPS:
                old[int(r["gamma"]), seed, k] = [float(r[f]) for f in ("rv_frozen", "rv_3")]
    for g in SIGNS:
        for i, mode in enumerate(("frozen", "sync")):
            returns = run_mode(seeds, mode, dict(gamma_sign=g, **params))
            for k in STEPS:
                rv = mean_session_rv(returns, k, 0, "full")
                np.testing.assert_allclose(rv, [old[g, seed, k][i] for seed in seeds], atol=1e-13, rtol=0)


def run():
    fit, model, news_pass = driver.fitted()
    params = dict(depth=1., minute_sigma=fit["minute_sigma"], seasonality=fit["seasonality"],
                  volatility_model=model, news_pass=news_pass)
    validate_design(params)
    rows = []
    for start in range(0, len(SEEDS), 64):
        seeds = SEEDS[start:start + 64]
        reference_frozen = None
        for g in SIGNS:
            columns = {}
            for mode in MODES:
                returns = run_mode(seeds, mode, dict(gamma_sign=g, **params))
                if mode == "frozen":
                    if reference_frozen is None:
                        reference_frozen = returns
                    else:
                        np.testing.assert_array_equal(returns, reference_frozen)
                columns[mode] = measurements(returns)
            for (k, coverage, off) in columns["frozen"]:
                values = [columns[m][k, coverage, off] for m in MODES]
                rows.extend((seed, g, k, coverage, off, *rvs)
                            for seed, *rvs in zip(seeds, *values, strict=True))
        print(f"{start + len(seeds)}/{len(SEEDS)} seeds", flush=True)
    keys = {(s, g, k, cov, off) for s in SEEDS for g in SIGNS for k in STEPS
            for cov in COVERAGES for off in (*map(str, range(k)), "pooled")}
    if len(rows) != len(keys) or {r[:5] for r in rows} != keys:
        raise ValueError("Incomplete or duplicate paired rows")
    numbers = np.array([r[5:] for r in rows])
    if not np.isfinite(numbers).all() or numbers.min() < 0:
        raise ValueError("Invalid realized volatilities")
    with NamedTemporaryFile(mode="w", newline="", dir=HERE, delete=False) as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(sorted(rows))
    Path(stream.name).replace(HERE / "pairs.csv")


if __name__ == "__main__":
    run()
