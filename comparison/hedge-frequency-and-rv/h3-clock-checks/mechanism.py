# OpenAI Codex (https://openai.com/codex/).
"""Dealer clock experiment and within-block variance accounting. Generated with OpenAI Codex."""
import csv
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np

from mechanism_market import MINUTES, dealer_phases, simulate_batch
from market_frequency import simulate_batch as reference_batch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
from settings import fitted

INTERVALS = (3, 5, 15)
STEPS = (1, 3, 5, 15)
SEEDS = range(45_000_000, 45_000_256)
REGIMES = ("sync", "stagger")
METRICS = ("rv_pp", "minute_var_pct2", "cross_pct2", "block_var_pct2")


def measure(returns, step):
    """Four independently interpretable means across three days per replication."""
    blocks = returns.reshape(*returns.shape[:2], MINUTES // step, step)
    block_squares = (blocks.sum(axis=-1)**2).sum(axis=-1)
    minute_squares = (returns**2).sum(axis=-1)
    # Each minute contributes a product with all earlier returns in its block.
    products = (blocks[..., 1:] * blocks.cumsum(axis=-1)[..., :-1]).sum(axis=(-2, -1))
    cross = 2 * products
    np.testing.assert_allclose(minute_squares + cross, block_squares, atol=2e-18, rtol=4e-14)
    return np.column_stack([(100 * np.sqrt(block_squares)).mean(axis=1),
                            (10000 * minute_squares).mean(axis=1),
                            (10000 * cross).mean(axis=1),
                            (10000 * block_squares).mean(axis=1)])


def save(filename, rows):
    with NamedTemporaryFile(mode="w", newline="", dir=HERE, delete=False) as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    Path(stream.name).replace(HERE / filename)


def validate_design(params):
    for h in INTERVALS:
        phases = dealer_phases(SEEDS, h)
        for row in phases:
            counts = np.bincount(row, minlength=h)
            assert counts.min() > 0 and np.ptp(counts) <= 1
            opportunities = (np.arange(MINUTES)[:, None] % h == row).sum(axis=0)
            np.testing.assert_array_equal(opportunities, np.full(20, MINUTES // h))
    # Read-only control for all outputs, including a new interval and rare h=1 equivalence.
    for h, active, stagger in [(1, False, False), (3, True, False), (1, True, True)]:
        options = dict(rebalance=active, hedge_every=h, **params)
        reference = reference_batch([117, 118], **options)
        trial = simulate_batch([117, 118], staggered=stagger, **options)
        for key in reference:
            np.testing.assert_array_equal(trial[key], reference[key])
    synthetic = np.zeros((1, 1, 390))
    synthetic[0, 0, :2] = [.001, -.001]
    np.testing.assert_allclose(measure(synthetic, 3)[0], [0, .02, -.02, 0], atol=1e-14)


def reference():
    with (HERE.parent / "h3-rv-sampling/raw.csv").open() as src:
        return {(int(r["seed"]), r["hedge"], int(r["rv_minutes"])): float(r["mean_rv"])
                for r in csv.DictReader(src) if r["cohort"] == "frequency_256"}


def run():
    fit, model, news_pass = fitted()
    params = dict(depth=1., gamma_sign=1, minute_sigma=fit["minute_sigma"],
                  seasonality=fit["seasonality"], volatility_model=model, news_pass=news_pass)
    validate_design(params)
    ref = reference()
    modes = [("frozen", 0), *((mode, h) for h in INTERVALS for mode in REGIMES)]
    panel = {}
    for first in range(0, len(SEEDS), 64):
        seeds = SEEDS[first:first + 64]
        for mode, h in modes:
            batch = simulate_batch(seeds, rebalance=h > 0, hedge_every=h or 1,
                                   staggered=mode == "stagger", **params)
            if not np.isfinite(batch["returns"]).all() or batch["cash_error"].max() > 1e-4 or batch["shares_error"].max() > 1e-6:
                raise ArithmeticError("Nonfinite returns or conservation failure")
            if mode != "stagger":
                inactive = np.arange(MINUTES) % h != 0 if h else np.ones(MINUTES, dtype=bool)
                if batch["hedge_flow"][:, :, inactive].any():
                    raise ArithmeticError("Unexpected trade in frozen or synchronized schedule")
            for step in STEPS:
                values = measure(batch["returns"], step)
                if step in (1, 5, 15) and (mode == "frozen" or (mode == "sync" and h in (5, 15))):
                    key = str(h) if h else mode
                    np.testing.assert_array_equal(values[:, 0], [ref[s, key, step] for s in seeds])
                for seed, metrics in zip(seeds, values, strict=True):
                    panel[mode, h, step, seed] = metrics
        print(f"Verified and processed {first + len(seeds)} of {len(SEEDS)} seeds", flush=True)
    raw = [dict(mode=mode, hedge=h, rv_minutes=k, seed=s, **dict(zip(METRICS, metrics, strict=True)))
           for (mode, h, k, s), metrics in sorted(panel.items())]
    assert len(raw) == len(modes) * len(STEPS) * len(SEEDS)
    summary = []
    for h in INTERVALS:
        for k in STEPS:
            for treatment, control in (("sync", "frozen"), ("stagger", "frozen"), ("stagger", "sync")):
                changes = np.array([panel[treatment, h, k, s] - panel[control, 0 if control == "frozen" else h, k, s]
                                    for s in SEEDS])
                means = changes.mean(axis=0)
                np.testing.assert_allclose(changes[:, 1] + changes[:, 2], changes[:, 3], atol=1e-13)
                summary.append(dict(hedge=h, rv_minutes=k, treatment=treatment, control=control,
                                    n=len(SEEDS), wins=int((changes[:, 0] < 0).sum()),
                                    ties=int((changes[:, 0] == 0).sum()),
                                    **dict(zip(("mean_delta_" + m for m in METRICS), means, strict=True))))
    save("mechanism_raw.csv", raw)
    save("mechanism_summary.csv", summary)


if __name__ == "__main__":
    run()
