# OpenAI Codex (https://openai.com/codex/).
"""Matched v5 gamma and frequency panel. Implementation generated with OpenAI Codex."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor, as_completed
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "h3-rv-depth"
spec = spec_from_file_location("frequency_grid", HERE.parent / "h3-frequency-depth" / "run.py")
grid = module_from_spec(spec)
spec.loader.exec_module(grid)
STEPS = (1, 3, 5, 15)
SIGNS = (-1, 1)
DEPTHS = tuple(grid.DEPTHS)
SEEDS = grid.SEEDS
RV_FIELDS = ["rv_frozen", *(f"rv_{interval}" for interval in STEPS)]
FIELDS = ["gamma", "depth", "seed", "rv_minutes", *RV_FIELDS]


def params(depth, sign):
    fit, model, news_pass = grid.fitted()
    return dict(depth=depth, gamma_sign=sign, minute_sigma=fit["minute_sigma"],
                seasonality=fit["seasonality"], volatility_model=model, news_pass=news_pass)


def mean_rv(returns, step):
    if step not in STEPS or returns.shape[1:] != (3, 390):
        raise ValueError("Expected three complete v5 sessions and a planned RV interval")
    blocks = returns.reshape(len(returns), 3, 390 // step, step).sum(axis=-1)
    return (100 * np.sqrt(np.square(blocks).sum(axis=-1))).mean(axis=1)


def simulate(depth, sign, seeds=SEEDS):
    rows = []
    configuration = params(depth, sign)
    for start in range(0, len(seeds), 64):
        batch = seeds[start:start + 64]
        columns = {step: [] for step in STEPS}
        for interval in (None, *STEPS):
            output = grid.frequency.checked_batch(batch, interval, configuration)
            for step in STEPS:
                columns[step].append(mean_rv(output["returns"], step))
            del output
        for step, values in columns.items():
            for seed, *rvs in zip(batch, *values, strict=True):
                rows.append((sign, depth, seed, step, *rvs))
    return rows


def check_v5_baseline():
    reference = {}
    with (HERE.parents[2] / "v5/results/replications.csv").open() as src:
        for r in csv.DictReader(src):
            reference[int(r["gamma"]), float(r["depth"]), int(r["dynamic"]), int(r["seed"])] = float(r["day"])
    for sign in SIGNS:
        for depth in sorted({d for g, d, dynamic, seed in reference}):
            for dynamic, interval in ((0, None), (1, 1)):
                seeds = sorted(s for g, d, flag, s in reference if (g, d, flag) == (sign, depth, dynamic))
                if len(seeds) != 64:
                    raise ValueError("Incomplete original v5 reference")
                expected = [reference[sign, depth, dynamic, seed] for seed in seeds]
                output = grid.frequency.checked_batch(seeds, interval, params(depth, sign))
                np.testing.assert_allclose(mean_rv(output["returns"], 1), expected, rtol=0, atol=1e-13)


def validate(panel):
    expected = {(g, d, s, k) for g in SIGNS for d in DEPTHS for s in SEEDS for k in STEPS}
    if panel.keys() != expected:
        raise ValueError("Incomplete signed panel")
    values = np.asarray(list(panel.values()))
    if not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("Invalid RV")
    with (OLD / "raw.csv").open() as src:
        seen = set()
        for r in csv.DictReader(src):
            key = (1, float(r["depth"]), int(r["seed"]), int(r["rv_minutes"]))
            if key in seen:
                raise ValueError("Duplicate key in reference")
            seen.add(key)
            old_columns = [0, 1, 3, 4]
            current = np.array(panel[key])[old_columns]
            np.testing.assert_array_equal(current, [float(r[RV_FIELDS[i]]) for i in old_columns])
        if seen != {key for key in expected if key[0] == 1 and key[3] != 3}:
            raise ValueError("Incomplete reference")
    for g, d, s, k in expected:
        if g == 1 and panel[1, d, s, k][0] != panel[-1, d, s, k][0]:
            raise ValueError("Signed frozen benchmarks diverge")


def read_panel():
    panel = {}
    with (HERE / "raw.csv").open() as src:
        for row in csv.DictReader(src):
            key = int(row["gamma"]), float(row["depth"]), int(row["seed"]), int(row["rv_minutes"])
            if key in panel:
                raise ValueError("Duplicate gamma/depth/seed/RV step")
            panel[key] = tuple(float(row[f]) for f in RV_FIELDS)
    validate(panel)
    return panel


def run(workers):
    check_v5_baseline()
    panel = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        jobs = [pool.submit(simulate, d, g) for d in DEPTHS for g in SIGNS]
        for i, future in enumerate(as_completed(jobs), 1):
            for sign, depth, seed, step, *values in future.result():
                key = (sign, depth, seed, step)
                if key in panel:
                    raise ValueError("Duplicate run")
                panel[key] = values
            if i % 10 == 0:
                print(f"{i}/{len(jobs)} depth/sign blocks", flush=True)
    validate(panel)
    with NamedTemporaryFile(mode="w", newline="", dir=HERE, delete=False) as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(FIELDS)
        for key, values in sorted(panel.items()):
            writer.writerow((*key, *values))
    Path(target.name).replace(HERE / "raw.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    run(args.workers)
