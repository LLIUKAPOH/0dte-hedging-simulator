# OpenAI Codex (https://openai.com/codex/).
"""Phase sensitivity and fresh-seed replication for v5. Prepared with OpenAI Codex."""
import argparse
import csv
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
FREQUENCY = HERE.parent / "h3-frequency"
sys.path.insert(0, str(FREQUENCY))
spec = spec_from_file_location("hedge_frequency_driver", FREQUENCY / "run.py")
driver = module_from_spec(spec)
spec.loader.exec_module(driver)
from inference import holm

STEPS = (1, 3, 5, 15)
PAIRS = {1: {(1, 1): 1, (1, 5): -1, (5, 5): -1, (5, 15): 1},
         6: {(1, 1): -1, (5, 1): 1}}
OLD = tuple(range(45_000_000, 45_000_256))
FRESH = tuple(range(46_000_000, 46_000_256))
PHASE_HEADER = ["seed", "step", "offset", "coverage", "fixed", *(f"active_{h}" for h in STEPS)]
FRESH_HEADER = ["depth", "seed", "hedge", "step", "fixed", "active"]


def atomic_csv(name, header, rows):
    with NamedTemporaryFile("w", newline="", dir=HERE, delete=False) as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    os.replace(out.name, HERE / name)


def read(name):
    with (HERE / name).open(newline="") as source:
        return list(csv.DictReader(source))


def mean_session_rv(returns, step, offset, coverage):
    """Treat open/close as endpoints, or compare equally many complete blocks."""
    days = returns.shape[-1]
    if days % step or not 0 <= offset < step:
        raise ValueError("Unexpected phase or incomplete session")
    if coverage == "full":
        starts = np.arange(offset or step, days, step)
        blocks = np.add.reduceat(returns, np.r_[0, starts], axis=-1)
    elif coverage == "equal":
        stop = offset + days - step
        interior = returns[..., offset:stop]
        blocks = interior.reshape(*returns.shape[:-1], days // step - 1, step).sum(axis=-1)
    else:
        raise ValueError(coverage)
    return (100 * np.sqrt(np.square(blocks).sum(axis=-1))).mean(axis=1)


def simulate(job):
    cohort, depth, start = job
    seeds = list(range(start, start + 64))
    fit, model, news_pass = driver.fitted()
    params = dict(depth=depth, gamma_sign=1, minute_sigma=fit["minute_sigma"],
                  seasonality=fit["seasonality"], volatility_model=model, news_pass=news_pass)
    hs = STEPS if cohort == "old" else sorted({h for h, _ in PAIRS[depth]})
    ks = STEPS if cohort == "old" else sorted({k for _, k in PAIRS[depth]})
    values = defaultdict(dict)
    for h in (0, *hs):
        returns = driver.checked_batch(seeds, h or None, params)["returns"]
        for k in ks:
            offsets = range(k) if cohort == "old" else (0,)
            for off in offsets:
                for coverage in (("full", "equal") if cohort == "old" else ("full",)):
                    values[k, off, coverage][h] = mean_session_rv(returns, k, off, coverage)
    rows = []
    if cohort == "old":
        for (k, off, coverage), x in values.items():
            rows.extend((seed, k, off, coverage, *values_h)
                        for seed, *values_h in zip(seeds, *(x[h] for h in (0, *STEPS)), strict=True))
    else:
        for h, k in PAIRS[depth]:
            x = values[k, 0, "full"]
            rows.extend((depth, s, h, k, a, b) for s, a, b in zip(seeds, x[0], x[h], strict=True))
    return cohort, rows


def run(workers):
    jobs = [(c, d, s) for c, d, seeds in (("old", 1, OLD), ("new", 1, FRESH), ("new", 6, FRESH))
            for s in seeds[::64]]
    output = defaultdict(list)
    with ProcessPoolExecutor(max_workers=workers) as executor:
        for job, (cohort, rows) in zip(jobs, executor.map(simulate, jobs), strict=True):
            output[cohort].extend(rows)
            print(*job, "done", flush=True)
    atomic_csv("phase_replication_offsets_raw.csv", PHASE_HEADER, output["old"])
    atomic_csv("phase_replication_fresh_raw.csv", FRESH_HEADER, output["new"])


def summarize():
    rows = read("phase_replication_offsets_raw.csv")
    phase = defaultdict(dict)
    for r in rows:
        key = (int(r["step"]), int(r["offset"]), r["coverage"])
        s = int(r["seed"])
        if s in phase[key]:
            raise ValueError("Duplicate phase observation")
        phase[key][s] = [float(r[c]) for c in PHASE_HEADER[4:]]
    expected = {(k, off, cov) for k in STEPS for off in range(k) for cov in ("full", "equal")}
    assert set(phase) == expected and all(set(x) == set(OLD) for x in phase.values())
    with (HERE.parent / "h3-rv-depth" / "raw.csv").open() as source:
        baseline = {(int(r["seed"]), int(r["rv_minutes"])): [float(r[c]) for c in
                    ("rv_frozen", "rv_1", "rv_5", "rv_15")] for r in csv.DictReader(source)
                    if float(r["depth"]) == 1}
    assert len(baseline) == len(OLD) * 3
    for (s, k), reference in baseline.items():
        np.testing.assert_allclose(np.array(phase[k, 0, "full"][s])[[0, 1, 3, 4]],
                                   reference, atol=1e-13, rtol=0)
    output = []
    for k in STEPS:
        for cov in ("full", "equal"):
            matrices = [np.array([phase[k, off, cov][s] for s in OLD]) for off in range(k)]
            for off, mat in [*enumerate(matrices), ("pooled", np.mean(matrices, axis=0))]:
                for h, series in zip(STEPS, mat[:, 1:].T, strict=True):
                    delta = series - mat[:, 0]
                    output.append((h, k, off, cov, len(delta), sum(delta < 0), sum(delta == 0),
                                   sum(delta < -.01), delta.mean(), np.median(delta)))
    atomic_csv("phase_replication_offsets.csv",
               ["hedge", "step", "offset", "coverage", "n", "lower", "ties", "lower_001",
                "mean_pp", "median_pp"], output)

    sample = defaultdict(dict)
    for r in read("phase_replication_fresh_raw.csv"):
        key = (int(r["depth"]), int(r["hedge"]), int(r["step"]))
        s = int(r["seed"])
        if s in sample[key]:
            raise ValueError("Duplicate replication observation")
        sample[key][s] = float(r["active"]) - float(r["fixed"])
    expected = {(d, h, k) for d in PAIRS for h, k in PAIRS[d]}
    assert set(sample) == expected and all(set(x) == set(FRESH) for x in sample.values())
    draws = np.random.default_rng(20261124).integers(0, len(FRESH), size=(20_000, len(FRESH)))
    output, pvalues = [], []
    for (d, h, k), rep in sorted(sample.items()):
        delta = np.array([rep[s] for s in FRESH])
        assert np.isfinite(delta).all()
        lo, hi = np.quantile(delta[draws].mean(axis=1), [.025, .975])
        direction = PAIRS[d][h, k]
        for threshold in (0., .01):
            n = len(delta)
            wins = int(sum(direction * delta > threshold))
            test = binomtest(wins, n, p=.5, alternative="greater")
            ci = binomtest(wins, n).proportion_ci(confidence_level=.95, method="exact")
            pvalues.append(test.pvalue)
            output.append([d, h, k, direction, threshold, n, wins, ci.low, ci.high, sum(delta < 0),
                           sum(delta < -.01), delta.mean(), lo, hi, np.median(delta), test.pvalue])
    for row, adj in zip(output, holm(pvalues), strict=True):
        row.append(adj)
    atomic_csv("phase_replication_fresh.csv",
               ["depth", "hedge", "step", "direction", "threshold_pp", "n", "beyond",
                "prob_low", "prob_high", "lower", "lower_001", "mean_pp", "mean_lo", "mean_hi",
                "median_pp", "p", "p_holm"], output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--summary-only", action="store_true")
    args = parser.parse_args()
    if not args.summary_only:
        run(args.workers)
    summarize()
