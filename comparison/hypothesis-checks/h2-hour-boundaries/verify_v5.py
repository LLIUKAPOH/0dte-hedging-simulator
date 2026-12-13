# OpenAI Codex (https://openai.com/codex/).
"""Independently verify H2 from the original v5 auction. Prepared with OpenAI Codex."""
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
from market import simulate_batch
from settings import fitted

SEEDS = range(48_000_000, 48_000_256)
DEPTHS = (.5, 2.)
STEPS = (1, 3, 5, 15)
WINDOWS = {"previous": 270, "last": 330}
TOLERANCE = 1e-13


def rules(step):
    return ("full", "equal", "literal_equal_59") if step == 1 else ("full", "equal")


def segments(step, phase, rule):
    """Return half-open segments in local minute offsets of the 60-minute window."""
    if rule == "literal_equal_59":
        return [(i, i+1) for i in range(59)]
    if rule == "equal" and step > 1:
        return [(i, i+step) for i in range(phase, 60-step, step)]
    cuts = [0, *(i for i in range(1, 60) if i % step == phase), 60]
    return list(zip(cuts[:-1], cuts[1:], strict=True))


def measure(hour, step, phase, rule):
    squares = np.zeros(hour.shape[:2])
    for left, right in segments(step, phase, rule):
        block_return = np.zeros_like(squares)
        for minute in range(left, right):
            block_return += hour[..., minute]
        squares += block_return**2
    return (100 * np.sqrt(squares)).mean(axis=1)


def simulate():
    fit, volatility, news = fitted()
    config = dict(gamma_sign=-1, minute_sigma=fit["minute_sigma"], seasonality=fit["seasonality"],
                  volatility_model=volatility, news_pass=news)
    phases = {}
    effects = {}
    for depth in DEPTHS:
        for first in range(0, len(SEEDS), 64):
            seeds = SEEDS[first:first+64]
            paths = [simulate_batch(seeds, depth=depth, rebalance=active, **config)["returns"]
                     for active in (False, True)]
            for window, start in WINDOWS.items():
                hours = [path[..., start:start+60] for path in paths]
                for step in STEPS:
                    for rule in rules(step):
                        changes = []
                        for phase in range(step):
                            frozen, active = (measure(hour, step, phase, rule) for hour in hours)
                            changes.append(active-frozen)
                            for s, a, b in zip(seeds, frozen, active, strict=True):
                                phases[s, depth, window, step, phase, rule] = (a, b)
                        for s, change in zip(seeds, np.mean(changes, axis=0), strict=True):
                            effects[s, depth, window, step, rule] = change
    return phases, effects


def close(actual, expected):
    np.testing.assert_allclose(actual, expected, atol=TOLERANCE, rtol=0)


def verify(phases, effects):
    phase_count = len(phases)
    largest_error = 0.
    with (HERE / "data/phase_pairs.csv").open(newline="") as src:
        for r in csv.DictReader(src):
            key = int(r["seed"]), float(r["depth"]), r["window"], int(r["step"]), int(r["phase"]), r["rule"]
            actual = phases.pop(key)
            errors = np.abs(np.subtract(actual, [float(r["frozen"]), float(r["active"])]))
            largest_error = max(largest_error, *errors)
            if not (errors <= TOLERANCE).all():
                raise ValueError(f"Phase RV mismatch at {key}: {errors}")
    if phases:
        raise ValueError("Missing saved phase rows")

    contrasts = {}
    for step in STEPS:
        for rule in rules(step):
            depth_changes = []
            for depth in DEPTHS:
                depth_changes.append(np.array([effects[s, depth, "last", step, rule] -
                                               effects[s, depth, "previous", step, rule] for s in SEEDS]))
            contrasts[step, rule] = depth_changes[0] - depth_changes[1]
        contrasts[step, "equal_minus_full"] = contrasts[step, "equal"] - contrasts[step, "full"]
    contrasts[1, "literal_59_minus_full"] = contrasts[1, "literal_equal_59"] - contrasts[1, "full"]

    expected_keys = {(s, k) for s in SEEDS for k in STEPS}
    with (HERE / "data/seed_h2.csv").open(newline="") as src:
        for r in csv.DictReader(src):
            s, k = int(r["seed"]), int(r["step"])
            expected_keys.remove((s, k))
            for (step, field), values in contrasts.items():
                if step == k:
                    close(values[s-SEEDS.start], float(r[field]))
    if expected_keys:
        raise ValueError("Missing saved seed contrasts")

    labels = {"full": "H2_full", "equal": "H2_equal", "literal_equal_59": "H2_literal_equal_59"}
    expected = {}
    for (k, field), x in contrasts.items():
        if k == 1 and field in ("equal", "equal_minus_full"):
            continue
        label = "H2_full_equal" if (k, field) == (1, "full") else labels.get(field, field)
        mean = x.mean()
        width = t.ppf(.975, len(x)-1)*x.std(ddof=1)/np.sqrt(len(x))
        expected[k, label] = (mean, mean-width, mean+width)
    with (HERE / "results/h2.csv").open(newline="") as src:
        for r in csv.DictReader(src):
            key = int(r["step"]), r["contrast"]
            close(expected.pop(key), [float(r[c]) for c in ("mean_pp", "ci_low", "ci_high")])
    if expected:
        raise ValueError("Missing saved summary contrasts")
    print(f"Verified {phase_count} phase pairs, {len(SEEDS)*len(STEPS)} seed rows and all H2 means/CIs. "
          f"Maximum absolute RV difference: {largest_error:.3g} pp.")


if __name__ == "__main__":
    verify(*simulate())
