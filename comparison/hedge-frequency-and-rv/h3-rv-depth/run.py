# OpenAI Codex (https://openai.com/codex/).
"""Matched-depth extension of the v5 RV sampling study. Prepared with OpenAI Codex."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

HERE = Path(__file__).resolve().parent


def load_study(name, directory, filename="run.py"):
    spec = spec_from_file_location(name, HERE.parent / directory / filename)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


grid = load_study("depth_driver", "h3-frequency-depth")
sampling = load_study("sampling_driver", "h3-rv-sampling")
FIELDS = ["depth", "seed", "rv_minutes", "rv_frozen", "rv_1", "rv_5", "rv_15"]


def simulate_depth(depth):
    fit, model, news_pass = grid.fitted()
    params = dict(depth=depth, gamma_sign=1, minute_sigma=fit["minute_sigma"],
                  seasonality=fit["seasonality"], volatility_model=model, news_pass=news_pass)
    result = []
    for start in range(0, len(grid.SEEDS), 64):
        seeds = grid.SEEDS[start:start+64]
        columns = {step: [] for step in sampling.STEPS}
        for interval in (None, *grid.frequency.SCHEDULES):
            batch = grid.frequency.checked_batch(seeds, interval, params)
            for step in columns:
                columns[step].append(sampling.daily_rv(batch["returns"], step).mean(axis=1))
            del batch
        for step, rvs in columns.items():
            result.extend((depth, seed, step, *values) for seed, *values in zip(seeds, *rvs, strict=True))
    return result


def validate(rows):
    values = {(d, seed, step): rv for d, seed, step, *rv in rows}
    expected = {(d, s, k) for d in grid.DEPTHS for s in grid.SEEDS for k in sampling.STEPS}
    if len(values) != len(rows) or values.keys() != expected:
        raise ValueError("Incomplete or duplicate panel")
    matrix = np.array(list(values.values()))
    if not np.isfinite(matrix).all() or np.any(matrix < 0):
        raise ValueError("Invalid RV")
    with (HERE.parent / "h3-frequency-depth/raw.csv").open() as src:
        minute = {(float(r["depth"]), int(r["seed"])): [float(r[c]) for c in FIELDS[3:]]
                  for r in csv.DictReader(src)}
    np.testing.assert_array_equal([values[d, s, 1] for d in grid.DEPTHS for s in grid.SEEDS],
                                  [minute[d, s] for d in grid.DEPTHS for s in grid.SEEDS])
    with (HERE.parent / "h3-rv-sampling/raw.csv").open() as src:
        prior = {(int(r["seed"]), int(r["rv_minutes"]), r["hedge"]): float(r["mean_rv"])
                 for r in csv.DictReader(src) if r["cohort"] == "frequency_256"}
    for s in grid.SEEDS:
        for k in sampling.STEPS:
            np.testing.assert_array_equal(values[1., s, k], [prior[s, k, h] for h in sampling.SCHEDULES])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = []
        for depth, block in zip(grid.DEPTHS, pool.map(simulate_depth, grid.DEPTHS), strict=True):
            rows.extend(block)
            print(f"D={depth:g} complete", flush=True)
    validate(rows)
    with NamedTemporaryFile("w", dir=HERE, delete=False, newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)
    Path(out.name).replace(HERE / "raw.csv")
