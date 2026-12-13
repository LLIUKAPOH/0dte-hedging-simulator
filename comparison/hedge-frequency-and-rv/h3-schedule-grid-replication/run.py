# OpenAI Codex (https://openai.com/codex/).
"""Independent v5 schedule-grid replication. Implementation generated with OpenAI Codex."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIGNED_DIR = HERE.parent / "h3-signed-rv-depth"
spec = spec_from_file_location("signed_depth_study", SIGNED_DIR / "run.py")
signed = module_from_spec(spec)
spec.loader.exec_module(signed)
sys.path.insert(0, str(HERE.parent / "h3-clock-checks"))
from phase_replication import mean_session_rv

DEPTHS, STEPS, SIGNS = signed.DEPTHS, signed.STEPS, signed.SIGNS
SEEDS = tuple(range(48_000_000, 48_000_256))
CLOCKS = ("open", "pooled")
FIELDS = ["depth", "gamma", "seed", "rv_minutes", "clock", *signed.RV_FIELDS]


def check_seed_cohort():
    cohort = set(SEEDS)
    # Freshness is a historical comparison. Later diagnostics deliberately reuse this cohort.
    sources = [ROOT / d for d in ("v2", "v3", "v4-daily", "v4", "v5")]
    predecessors = ("SPY-market-data/news-response-calibration", "hypothesis-checks/h2-expiry-clock", "depth-and-news/h3-depth", "depth-and-news/h3-depth-factorial", "depth-and-news/h3-depth-replication",
                    "depth-and-news/h3-factorial", "hedge-frequency-and-rv/h3-frequency", "hedge-frequency-and-rv/h3-frequency-depth", "depth-and-news/h3-impulse",
                    "hedge-frequency-and-rv/h3-rv-sampling", "hedge-frequency-and-rv/h3-rv-depth", "hedge-frequency-and-rv/h3-signed-rv-depth", "hedge-frequency-and-rv/h3-clock-checks",
                    "hedge-frequency-and-rv/h3-three-minute-replication")
    sources.extend(HERE.parents[1] / name for name in predecessors)
    checked = 0
    for directory in sources:
        for path in sorted(directory.rglob("*.csv")):
            with path.open(newline="") as src:
                reader = csv.reader(src)
                header = next(reader, [])
                if "seed" not in header:
                    continue
                column = header.index("seed")
                if any(int(row[column]) in cohort for row in reader):
                    raise ValueError(f"Replication seed reused in {path.relative_to(ROOT)}")
                checked += 1
    if not checked:
        raise ValueError("No prior seed panels available")
    print(f"Fresh cohort checked against {checked} prior seed panels", flush=True)


def measure(returns, step):
    phases = [mean_session_rv(returns, step, phase, "full") for phase in range(step)]
    opened = phases[0]
    pooled = opened if step == 1 else np.mean(phases, axis=0)
    return opened, pooled


def block(depth, seeds):
    controls = None
    rows = []
    for sign in SIGNS:
        params = signed.params(depth, sign)
        columns = {(k, c): [] for k in STEPS for c in CLOCKS}
        for hedge in (None, *STEPS):
            output = signed.grid.frequency.checked_batch(seeds, hedge, params)
            returns = output["returns"]
            if returns.shape != (len(seeds), 3, 390):
                raise ValueError("Incomplete sessions")
            if hedge is None:
                if controls is None:
                    controls = returns
                else:
                    np.testing.assert_array_equal(controls, returns)
            for k in STEPS:
                for clock, values in zip(CLOCKS, measure(returns, k), strict=True):
                    columns[k, clock].append(values)
        for (k, clock), modes in columns.items():
            for seed, *values in zip(seeds, *modes, strict=True):
                rows.append((depth, sign, seed, k, clock, *values))
    return rows


def validate_reference():
    # Check full-day phase boundaries independently using short edge and interior impulses.
    synthetic = np.zeros((2, 3, 390))
    synthetic[:, :, [0, 1, 2, 3, 10, 387, 388, 389]] = [.01, -.008, .021, -.03, .007, -.01, .02, .009]
    for k in STEPS:
        phases = []
        for phase in range(k):
            cuts = [0, *range(phase or k, 390, k), 390]
            sums = np.stack([synthetic[..., i:j].sum(axis=-1) for i, j in zip(cuts[:-1], cuts[1:])], axis=-1)
            phases.append((100 * np.sqrt((sums ** 2).sum(axis=-1))).mean(axis=1))
        actual = measure(synthetic, k)
        np.testing.assert_allclose(actual, [phases[0], np.mean(phases, axis=0)], rtol=0, atol=1e-13)

    seeds = signed.SEEDS[:2]
    test_depths = (.5, 1., 12.)
    with (SIGNED_DIR / "raw.csv").open() as source:
        old = {(float(r["depth"]), int(r["gamma"]), int(r["seed"]), int(r["rv_minutes"])):
               [float(r[f]) for f in signed.RV_FIELDS] for r in csv.DictReader(source)
               if int(r["seed"]) in seeds and float(r["depth"]) in test_depths}
    for d in test_depths:
        for d, g, s, k, clock, *values in block(d, seeds):
            if clock == "open":
                np.testing.assert_allclose(values, old[d, g, s, k], rtol=0, atol=1e-13)

    seeds = (47_000_000, 47_000_001)
    with (HERE.parent / "h3-three-minute-replication/pairs.csv").open() as source:
        old = {(int(r["gamma"]), int(r["seed"]), int(r["rv_minutes"]), r["offset"]):
               [float(r["frozen"]), float(r["sync"])] for r in csv.DictReader(source)
               if int(r["seed"]) in seeds and r["coverage"] == "full"}
    for _, g, s, k, clock, frozen, _, sync, _, _ in block(1., seeds):
        if k in (3, 5):
            key = (g, s, k, "0" if clock == "open" else "pooled")
            np.testing.assert_allclose([frozen, sync], old[key], rtol=0, atol=1e-13)


def simulate_depth(depth):
    rows = []
    for i in range(0, len(SEEDS), 64):
        rows.extend(block(depth, SEEDS[i:i + 64]))
    expected = {(depth, g, s, k, c) for g in SIGNS for s in SEEDS for k in STEPS for c in CLOCKS}
    if len(rows) != len(expected) or {r[:5] for r in rows} != expected:
        raise ValueError(f"Incomplete matched panel at depth {depth}")
    values = np.array([r[5:] for r in rows])
    if not np.isfinite(values).all() or values.min() < 0:
        raise ValueError(f"Invalid RV at depth {depth}")
    return sorted(rows)


def run(workers):
    check_seed_cohort()
    validate_reference()
    print("Reference panels, phase calculations and frozen controls verified", flush=True)
    with NamedTemporaryFile(mode="w", newline="", dir=HERE, delete=False) as stream:
        path = Path(stream.name)
        try:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(FIELDS)
            with ProcessPoolExecutor(max_workers=workers) as executor:
                for i, rows in enumerate(executor.map(simulate_depth, DEPTHS), 1):
                    writer.writerows(rows)
                    if i % 5 == 0:
                        print(f"{i}/{len(DEPTHS)} depths complete", flush=True)
        except BaseException:
            path.unlink(missing_ok=True)
            raise
    path.replace(HERE / "pairs.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    run(args.workers)
