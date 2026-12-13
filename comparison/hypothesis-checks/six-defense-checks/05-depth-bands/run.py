# OpenAI Codex (https://openai.com/codex/).
"""Simultaneous confidence bands across paired depth profiles. Prepared with OpenAI Codex."""
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import beta, binomtest

HERE = Path(__file__).resolve().parent
GRID = HERE.parents[2] / "hedge-frequency-and-rv"
SOURCES = {
    45_000_000: GRID / "h3-phase-cohort-check/data/pairs_45m.csv.gz",
    48_000_000: GRID / "h3-schedule-grid-replication/pairs.csv",
}
CURVES = ((1, 1), (3, 5))  # hedge interval, RV sampling
BOOTSTRAPS = 20_000


def read_profile(start, path):
    records = {}
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as src:
        for row in csv.DictReader(src):
            if row["clock"] != "pooled" or int(row["gamma"]) != 1:
                continue
            for h, k in CURVES:
                if int(row["rv_minutes"]) != k:
                    continue
                key = int(row["seed"]), h, float(row["depth"])
                if key in records:
                    raise ValueError(f"Duplicate {key} in {path}")
                records[key] = float(row[f"rv_{h}"]) - float(row["rv_frozen"])
    depths = np.array(sorted({d for _, _, d in records}))
    seeds = np.arange(start, start+256)
    if len(depths) != 40 or len(records) != 256*2*40:
        raise ValueError("Incomplete replication grid")
    delta = np.array([[[records[s, h, d] for d in depths] for h, _ in CURVES] for s in seeds])
    if not np.isfinite(delta).all():
        raise ValueError("Invalid RV")
    return depths, seeds, delta


def bootstrap_radius(groups, rng):
    # A single seed draw chooses its results for all depths AND both curves.
    matrices = [a.reshape(len(a), -1).astype(float) for a in groups]
    sample_size = sum(map(len, matrices))
    mean = sum(m.sum(axis=0) for m in matrices) / sample_size
    maxima = []
    for first in range(0, BOOTSTRAPS, 128):
        count = min(128, BOOTSTRAPS-first)
        totals = np.zeros((count, mean.size))
        for matrix in matrices:
            n = len(matrix)
            weights = rng.multinomial(n, np.ones(n)/n, size=count)
            totals += weights @ matrix
        maxima.extend(np.max(np.abs(totals/sample_size-mean), axis=1))
    return float(np.quantile(maxima, .95, method="higher"))


def exact_bands(successes, n, n_cells):
    tail = .05/(2*n_cells)
    lo = np.zeros_like(successes, dtype=float)
    hi = np.ones_like(successes, dtype=float)
    mask = successes > 0
    lo[mask] = beta.ppf(tail, successes[mask], n-successes[mask]+1)
    mask = successes < n
    hi[mask] = beta.isf(tail, successes[mask]+1, n-successes[mask])
    return lo, hi


def classify(lo, hi):
    return "above" if lo > .5 else "below" if hi < .5 else "unresolved"


def save_csv(name, rows):
    with (HERE/name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    cohorts = [read_profile(start, p) for start, p in SOURCES.items()]
    depths = cohorts[0][0]
    np.testing.assert_array_equal(depths, cohorts[1][0])
    seeds = np.concatenate([s for _, s, _ in cohorts])
    if len(np.unique(seeds)) != len(seeds):
        raise ValueError("Overlapping seed cohorts")
    differences = [v for _, _, v in cohorts]
    np.savez_compressed(HERE/"paired.npz", seed=seeds, depth=depths, hedge=[1,3], rv=[1,5],
                        delta_rv_pp=np.concatenate(differences))
    rows, ranges = [], []
    for i, (label, data) in enumerate([("combined", differences), ("45M", differences[:1]),
                                       ("48M", differences[1:])]):
        delta = np.concatenate(data)
        n = len(delta)
        counts = (delta < 0).sum(axis=0)
        lo, hi = exact_bands(counts, n, counts.size)
        radius = bootstrap_radius([a < 0 for a in data], np.random.default_rng(20261203+i))
        for curve, (h,k) in enumerate(CURVES):
            segment = None
            for j, depth in enumerate(depths):
                x = delta[:,curve,j]
                num = int(counts[curve,j])
                p = num/n
                low, high = float(lo[curve,j]), float(hi[curve,j])
                independent = binomtest(num,n).proportion_ci(1-.05/counts.size)
                np.testing.assert_allclose([low,high], list(independent), atol=2e-11, rtol=0)
                blo, bhi = max(0,p-radius), min(1,p+radius)
                status = classify(low,high)
                rows.append(dict(cohort=label, hedge=h, rv=k, depth=depth, n=n, lower=num,
                                 higher=int((x>0).sum()), ties=int((x==0).sum()),
                                 delta_mean_pp=x.mean(), lower_001=int((x<-.01).sum()),
                                 higher_001=int((x>.01).sum()), probability=p, exact_low=low,
                                 exact_high=high, exact_status=status, boot_low=blo, boot_high=bhi,
                                 boot_status=classify(blo,bhi), bootstrap_radius=radius))
                if segment is None or segment["status"] != status:
                    segment = dict(cohort=label, hedge=h, rv=k, status=status, first=depth,
                                   last=depth, grid_points=0)
                    ranges.append(segment)
                segment.update(last=depth,grid_points=segment["grid_points"]+1)
    # Compare every cohort-level result to the earlier independent summaries.
    for cohort, name in (("45M", "h3-phase-cohort-check/results/summary_45m.csv"),
                         ("48M", "h3-schedule-grid-replication/summary.csv")):
        with (GRID/name).open() as src:
            lookup = {(int(r["hedge"]), int(r["rv_minutes"]), float(r["depth"])): r
                      for r in csv.DictReader(src) if r["clock"] == "pooled" and r["gamma"] == "1"}
        for r in (r for r in rows if r["cohort"] == cohort):
            old = lookup[r["hedge"], r["rv"], r["depth"]]
            assert [r["lower"], r["higher"], r["ties"]] == [int(old[k]) for k in ("wins","losses","ties")]
            np.testing.assert_allclose(r["delta_mean_pp"],float(old["mean_pp"]),atol=1e-13,rtol=0)
    save_csv("bands.csv", rows)
    save_csv("ranges.csv", ranges)
    hashes = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCES.values()}
    (HERE/"audit.json").write_text(json.dumps(dict(inputs_sha256=hashes, unique_seeds=len(seeds),
         depths=len(depths), curves=len(CURVES), bootstrap_reps=BOOTSTRAPS,
         coverage_family=80, exact_endpoints_verified_with="scipy.stats.binomtest"), indent=2)+"\n")


if __name__ == "__main__":
    main()
