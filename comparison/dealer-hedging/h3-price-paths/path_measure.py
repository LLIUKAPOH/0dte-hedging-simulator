# OpenAI Codex (https://openai.com/codex/).
"""Paired pointwise price deviations on the frozen schedule grid. Generated with OpenAI Codex."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / "hedge-frequency-and-rv/h3-schedule-grid-replication"
spec = spec_from_file_location("schedule_grid", PREVIOUS / "run.py")
grid = module_from_spec(spec)
spec.loader.exec_module(grid)
RAW = ("gamma", "depth", "hedge", "seed", "day1_abs_pct", "day2_abs_pct", "day3_abs_pct",
       "day1_signed_pct", "day2_signed_pct", "day3_signed_pct", "abs_pct", "signed_pct")
SUMMARY = ("gamma", "depth", "hedge", "n", "mean_abs_pct", "abs_ci_low", "abs_ci_high",
           "mean_signed_pct", "signed_ci_low", "signed_ci_high")


def daily_deviations(active, fixed):
    if active.shape != fixed.shape or active.ndim != 3 or active.shape[1:] != (3, 390):
        raise ValueError("Expected complete paired three-day paths")
    if not all(np.isfinite(series).all() and (series > 0).all() for series in (active, fixed)):
        raise ValueError("Prices must be finite and positive")
    change = (active-fixed) / fixed * 100
    absolute = np.abs(change).mean(axis=2)
    signed = change.mean(axis=2)
    if np.any(np.abs(signed) > absolute + 1e-14):
        raise ArithmeticError("Absolute deviation below the magnitude of signed deviation")
    return absolute, signed


def simulate_depth(depth):
    # Match the original sampling, seeds, offsets and batch size.
    block_size = 64
    rvs = np.empty((len(grid.SIGNS), len(grid.SEEDS), 4, 2, 5))
    rows = []
    for start in range(0, len(grid.SEEDS), block_size):
        seeds = grid.SEEDS[start:start + block_size]
        frozen_other_sign = None
        for g, gamma in enumerate(grid.SIGNS):
            params = grid.signed.params(depth, gamma)
            for i, hedge in enumerate((None, *grid.STEPS)):
                batch = grid.signed.grid.frequency.checked_batch(seeds, hedge, params)
                for j, k in enumerate(grid.STEPS):
                    values = grid.measure(batch["returns"], k)
                    rvs[g, start:start+len(seeds), j, :, i] = np.column_stack(values)
                if hedge is None:
                    frozen = batch["prices"]
                    if frozen_other_sign is not None:
                        np.testing.assert_array_equal(frozen, frozen_other_sign)
                    frozen_other_sign = frozen
                    continue
                absolute, signed = daily_deviations(batch["prices"], frozen)
                for s, a, b in zip(seeds, absolute, signed, strict=True):
                    rows.append((gamma, depth, hedge, s, *a, *b, a.mean(), b.mean()))
    return rows, rvs


def prior_values():
    shape = (len(grid.DEPTHS), len(grid.SIGNS), len(grid.SEEDS), len(grid.STEPS), len(grid.CLOCKS), 5)
    result = np.full(shape, np.nan)
    by_depth = {d: i for i, d in enumerate(grid.DEPTHS)}
    with (PREVIOUS / "pairs.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            d, g = by_depth[float(row["depth"])], grid.SIGNS.index(int(row["gamma"]))
            seed = int(row["seed"]) - grid.SEEDS[0]
            if not 0 <= seed < len(grid.SEEDS):
                raise ValueError("Unexpected seed in previous panel")
            key = (d, g, seed, grid.STEPS.index(int(row["rv_minutes"])), grid.CLOCKS.index(row["clock"]))
            if np.isfinite(result[key]).any():
                raise ValueError("Duplicate row in previous panel")
            result[key] = [float(row[f]) for f in grid.signed.RV_FIELDS]
    if not np.isfinite(result).all():
        raise ValueError("Incomplete verification panel")
    return result


def save(name, header, rows):
    with NamedTemporaryFile("w", dir=HERE, delete=False, newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    Path(out.name).replace(HERE / name)


def summarize(rows):
    values = np.array(rows)
    draws = np.random.default_rng(20261124).integers(len(grid.SEEDS), size=(20000, len(grid.SEEDS)))
    # Multiplicity weights retain the seed resampling scheme without a 3D temporary.
    weights = np.stack([np.bincount(draw, minlength=len(grid.SEEDS)) for draw in draws]).astype(float)
    means = []
    for gamma in grid.SIGNS:
        for depth in grid.DEPTHS:
            for hedge in grid.STEPS:
                cell = values[(values[:,0]==gamma) & (values[:,1]==depth) & (values[:,2]==hedge)]
                cell = cell[cell[:,3].argsort()]
                np.testing.assert_array_equal(cell[:,3], grid.SEEDS)
                results = cell[:,-2:]
                lower, upper = np.quantile((weights @ results) / len(results), [.025, .975], axis=0)
                mean = results.mean(axis=0)
                means.append((gamma, depth, hedge, len(results), mean[0], lower[0], upper[0],
                              mean[1], lower[1], upper[1]))
    return means


def run(workers):
    toy = np.full((1, 3, 390), 100.)
    for offset, expected_abs, expected_signed in [(0., 0., 0.), (1., 1., 1.), (-1., 1., -1.)]:
        a, b = daily_deviations(toy + offset, toy)
        np.testing.assert_array_equal(a, np.full((1,3), expected_abs))
        np.testing.assert_array_equal(b, np.full((1,3), expected_signed))
    references = prior_values()
    all_rows = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, (rows, rvs) in enumerate(pool.map(simulate_depth, grid.DEPTHS)):
            np.testing.assert_array_equal(rvs, references[i])
            all_rows.extend(rows)
            if (i+1) % 5 == 0:
                print(f"{i+1}/{len(grid.DEPTHS)} depths matched", flush=True)
    if len(all_rows) != 40*2*4*256:
        raise ValueError("Incomplete paired deviation panel")
    save("path_raw.csv", RAW, sorted(all_rows))
    save("path_summary.csv", SUMMARY, summarize(all_rows))
    print(f"{references.size} RV values matched; saved {len(all_rows)} paired rows", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    run(args.workers)
