# OpenAI Codex (https://openai.com/codex/).
"""Recompute old-cohort full-session phase RVs with the frozen grid implementation. OpenAI Codex."""
import argparse
import csv
import gzip
from concurrent.futures import ProcessPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import NamedTemporaryFile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "h3-schedule-grid-replication"
OLD = range(45_000_000, 45_000_256)
RAW = HERE / "data" / "pairs_45m.csv.gz"


def load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


grid = load("source_grid", SOURCE / "run.py")


def simulate_depth(depth):
    rows = []
    for start in range(0, len(OLD), 64):
        rows.extend(grid.block(depth, OLD[start:start+64]))
    return sorted(rows)


def main(workers):
    if workers < 1:
        raise ValueError("Number of workers must be positive")
    RAW.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(dir=RAW.parent, delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        with gzip.open(tmp_path, "wt", newline="", compresslevel=5) as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerow(grid.FIELDS)
            with ProcessPoolExecutor(max_workers=workers) as pool:
                for i, rows in enumerate(pool.map(simulate_depth, grid.DEPTHS), start=1):
                    writer.writerows(rows)
                    if i % 5 == 0:
                        print(f"{i}/40 depths", flush=True)
        tmp_path.replace(RAW)
    finally:
        tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    main(parser.parse_args().workers)
