# OpenAI Codex (https://openai.com/codex/).
"""Run the prespecified v5 hedge-frequency experiment by depth. Generated with OpenAI Codex."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor, as_completed
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FREQUENCY = HERE.parent / "h3-frequency"
sys.path[:0] = [str(ROOT / "v5"), str(FREQUENCY), str(HERE.parents[1] / "depth-and-news/h3-depth-replication")]

from design import GRID
from inference import realized_vols
from settings import fitted

# Use the same driver checks, seed list and hedge schedules as the D=1 experiment.
spec = spec_from_file_location("frequency_reference_driver", FREQUENCY / "run.py")
frequency = module_from_spec(spec)
spec.loader.exec_module(frequency)

DEPTHS = GRID["v5"]
SEEDS = tuple(range(frequency.FIRST_SEED, frequency.FIRST_SEED + frequency.N))
FIELDS = ["depth", "seed", "rv_frozen", *(f"rv_{k}" for k in frequency.SCHEDULES)]


def simulate_depth(depth):
    fit, volatility_model, news_pass = fitted()
    params = dict(depth=depth, gamma_sign=1, minute_sigma=fit["minute_sigma"],
                  seasonality=fit["seasonality"], volatility_model=volatility_model,
                  news_pass=news_pass)
    rows = []
    for start in range(0, len(SEEDS), 64):
        block = SEEDS[start:start+64]
        columns = []
        for interval in (None, *frequency.SCHEDULES):
            output = frequency.checked_batch(block, interval, params)
            columns.append(realized_vols(output["returns"])["day"])
            del output
        rows.extend((depth, *row) for row in zip(block, *columns, strict=True))

    if depth == 1.0:
        with (FREQUENCY / "raw.csv").open(newline="") as file:
            reference = list(csv.DictReader(file))
        for row, saved in zip(rows, reference, strict=True):
            if row[1] != int(saved["seed"]):
                raise ValueError("D=1 seed mismatch")
            np.testing.assert_array_equal(row[2:], [float(saved[name]) for name in FIELDS[2:]])
    return rows


def run(workers):
    # Scheduling does not affect random tapes, which the simulator derives from each seed.
    scheduled = [1.0, *(depth for depth in DEPTHS if depth != 1.0)]
    results = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        running = {pool.submit(simulate_depth, depth): depth for depth in scheduled}
        for future in as_completed(running):
            depth = running[future]
            results[depth] = future.result()
            print(f"{len(results)}/{len(DEPTHS)} depths complete (D={depth:g})", flush=True)

    with NamedTemporaryFile(mode="w", newline="", dir=HERE, delete=False) as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(FIELDS)
        for depth in DEPTHS:
            writer.writerows(results[depth])
    Path(target.name).replace(HERE / "raw.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    run(args.workers)
