# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Generate paired H3 stress observations and verify overlapping legacy results."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from engine import batch

HERE = Path(__file__).resolve().parent
COMPARISON = HERE.parents[1]
POPULATION = COMPARISON / "hypothesis-checks/agent-population-behavior"
sys.path[:0] = [str(POPULATION), str(COMPARISON / "depth-and-news/h3-depth-replication")]
from design import GRID
from population_study import SCENARIOS, SEEDS, STEPS, mean_session_rv

HEADER = "scenario depth units hedge window rv_minutes clock seed fixed lag current".split()
WINDOWS = {"day": slice(None), "previous": slice(270, 330), "last": slice(330, 390)}
SEEDS = tuple(SEEDS)
EXTRA_COMPOSITION = {
    "depth_only": dict(population=(10, 50, 20, 20)),
    "flow_only": dict(population=(10, 50, 20, 20), trend_factor=2.5),
}
EXTRA_FLOW = {
    "news_half": {}, "news_double": {},
    "client_half": {"client_factor": 0.5}, "client_double": {"client_factor": 2.},
}
CONFIGS = {**SCENARIOS, **EXTRA_COMPOSITION, **EXTRA_FLOW}
POP_LABELS = tuple(SCENARIOS) + tuple(EXTRA_COMPOSITION)


def combinations():
    groups = [("base", depth, 650) for depth in GRID["v5"]]
    groups += [(scenario, 1., 650) for scenario in CONFIGS if scenario != "base"]
    groups += [("base", 1., units) for units in (0, 325, 1300)]
    assert len(groups) == len(set(groups)) == 66
    return groups


def measurements(path, windows):
    measured = {}
    if path.shape != (len(SEEDS), 3, 390) or not np.isfinite(path).all():
        raise ValueError("Incomplete or nonfinite price path")
    for window in windows:
        returns = path[..., WINDOWS[window]]
        for step in STEPS:
            phases = [mean_session_rv(returns, step, offset, "full") for offset in range(step)]
            measured[window, step, "phase_mean"] = np.mean(phases, axis=0)
            if window == "day":
                measured[window, step, "open"] = phases[0]
    return measured


def read_archives():
    """Keep source-specific columns for independent comparisons at shared cells."""
    archive = defaultdict(list)
    schedule_path = HERE.parent / "h3-schedule-grid-replication/pairs.csv"
    schedule = pd.read_csv(schedule_path)
    schedule = schedule[schedule.gamma == 1].sort_values("seed")
    for (depth, step, clock), frame in schedule.groupby(["depth", "rv_minutes", "clock"]):
        np.testing.assert_array_equal(frame.seed, SEEDS)
        clock_key = {"open": "open", "pooled": "phase_mean"}[clock]
        for hedge in STEPS:
            archive["base", depth, 650].append((
                "depth_grid", hedge, ("day", step, clock_key),
                frame.rv_frozen.to_numpy(), frame[f"rv_{hedge}"].to_numpy()
            ))
    if len(archive) != 40 or sum(map(len, archive.values())) != 40*4*4*2:
        raise ValueError("Incomplete depth archive")
    n_population = 0
    for path in ("pairs.csv.gz", "composition_extra_pairs.csv.gz"):
        table = pd.read_csv(POPULATION / path)
        table = table[(table.gamma == 1) & (table.depth == 1)].sort_values("seed")
        for (scenario, window, step), frame in table.groupby(["scenario", "window", "step"]):
            np.testing.assert_array_equal(frame.seed, SEEDS)
            archive[scenario, 1., 650].append((
                "population", 1, (window, step, "phase_mean"),
                frame.fixed.to_numpy(), frame.active.to_numpy()
            ))
            n_population += 1
    if n_population != len(POP_LABELS)*3*4:
        raise ValueError("Incomplete population archive")
    return archive


def simulate(job):
    (scenario, depth, units), reference = job
    config = CONFIGS[scenario]
    actual_depth = depth*.25 if scenario == "depth_only" else depth
    news_factor = {"news_half": .5, "news_double": 2.}.get(scenario, 1.)
    hours = units == 650 and depth == 1 and scenario in POP_LABELS
    fixed_path = batch(SEEDS, config, actual_depth, 1, units, "fixed", news_factor)
    fixed = measurements(fixed_path, WINDOWS if hours else ("day",))
    raw = {}
    discrepancies = defaultdict(float)
    counts = defaultdict(int)
    for hedge in STEPS:
        windows = WINDOWS if hours and hedge == 1 else ("day",)
        modes = []
        for mode in ("lag", "current"):
            path = batch(SEEDS, config, actual_depth, hedge, units, mode, news_factor)
            if units == 0:
                np.testing.assert_array_equal(fixed_path, path)
            modes.append(measurements(path, windows))
        lag, current = modes
        for key in lag:
            raw[hedge, *key] = (fixed[key], lag[key], current[key])

    for source, hedge, key, frozen_ref, lag_ref in reference:
        fixed_rv, lag_rv, current_rv = raw[hedge, *key]
        for name, actual, recorded in (("fixed", fixed[key], frozen_ref), ("lag", lag_rv, lag_ref)):
            # Check even when both archives describe the same population and schedule.
            err = np.max(np.abs(actual - recorded))
            discrepancies[source, name] = max(discrepancies[source, name], float(err))
            counts[source, name] += len(actual)
            np.testing.assert_allclose(actual, recorded, atol=1e-8, rtol=0,
                                       err_msg=f"{source}, {scenario}, D={depth}, h={hedge}, {key}")
        raw[hedge, *key] = (frozen_ref, lag_ref, current_rv)
    # A minute series has exactly one phase. In a few population cells one
    # clock comes from the reference CSV and the other from the fresh engine.
    for hedge in STEPS:
        minute_row = raw[hedge, "day", 1, "phase_mean"]
        np.testing.assert_allclose(raw[hedge, "day", 1, "open"], minute_row, atol=1e-8, rtol=0)
        raw[hedge, "day", 1, "open"] = minute_row
    return raw, dict(discrepancies), dict(counts)


def main(workers):
    groups = combinations()
    archive = read_archives()
    out_path = HERE / "pairs.csv.gz"
    tmp = out_path.with_suffix(".partial.gz")
    jobs = [(group, archive.get(group, ())) for group in groups]
    checked, errors = defaultdict(int), defaultdict(float)
    nrows = 0
    with ProcessPoolExecutor(workers) as pool, gzip.open(tmp, "wt", newline="", compresslevel=4) as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(HEADER)
        for completed, (group, result) in enumerate(zip(groups, pool.map(simulate, jobs), strict=True), 1):
            data, local_errors, local_counts = result
            for key, (fixed, lag, current) in data.items():
                writer.writerows((*group, *key, *row) for row in zip(SEEDS, fixed, lag, current, strict=True))
                nrows += len(fixed)
            for key, count in local_counts.items():
                checked[key] += count
                errors[key] = max(errors[key], local_errors[key])
            if completed % 10 == 0 or completed == len(jobs):
                print(f"{completed}/{len(jobs)} scenario-depth-volume settings", flush=True)
    expected = (len(groups)*4*4*2 + len(POP_LABELS)*2*4)*len(SEEDS)
    if nrows != expected:
        raise ValueError(f"Expected {expected} rows; got {nrows}")
    tmp.replace(out_path)
    audit = {
        "settings": len(groups), "pair_rows": nrows, "seeds": [SEEDS[0], SEEDS[-1]],
        "clocks": ["open", "phase_mean"], "positive_gamma": True,
        "archive_verification": {
            f"{source}_{mode}": {"n": count, "max_abs_error_rv_pp": errors[source, mode]}
            for (source, mode), count in sorted(checked.items())
        },
    }
    (HERE / "run_audit.json").write_text(json.dumps(audit, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4, choices=range(1, 5))
    main(parser.parse_args().workers)
