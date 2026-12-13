# OpenAI Codex (https://openai.com/codex/).
"""Paired RV contrasts for the independent hedge schedule grid. Prepared with OpenAI Codex."""
import csv
from functools import lru_cache
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / "v5"), str(HERE.parents[1] / "depth-and-news/h3-depth-replication")]
from design import GRID
from inference import holm

SEEDS = range(48_000_000, 48_000_256)
DEPTHS = GRID["v5"]
SIGNS = (-1, 1)
STEPS = (1, 3, 5, 15)
CLOCKS = ("open", "pooled")
ALTERNATIVES = (1, 5, 15)
MODES = ("rv_frozen", *(f"rv_{h}" for h in STEPS))
KEYS = [(g, d, k, c) for g in SIGNS for d in DEPTHS for k in STEPS for c in CLOCKS]
METADATA = ("gamma", "depth", "rv_minutes", "clock")


def read_panel(path):
    panel = {key: np.full((len(SEEDS), len(MODES)), np.nan) for key in KEYS}
    for_key = {key: np.zeros(len(SEEDS), dtype=bool) for key in KEYS}
    with path.open(newline="") as source:
        for row in csv.DictReader(source):
            seed = int(row["seed"])
            key = (int(row["gamma"]), float(row["depth"]), int(row["rv_minutes"]), row["clock"])
            if seed not in SEEDS or key not in panel:
                raise ValueError(f"Unexpected seed or cell: {seed}, {key}")
            position = seed - SEEDS.start
            if for_key[key][position]:
                raise ValueError(f"Repeated observation: {key}, {seed}")
            panel[key][position] = [float(row[m]) for m in MODES]
            for_key[key][position] = True
    for (g, d, k, c), matrix in panel.items():
        if not np.isfinite(matrix).all() or (matrix < 0).any():
            raise ValueError(f"Incomplete or invalid RVs for {(g, d, k, c)}")
        if k == 1 and c == "pooled":
            np.testing.assert_array_equal(matrix, panel[g, d, k, "open"])
        if g == 1:
            np.testing.assert_array_equal(matrix[:, 0], panel[-1, d, k, c][:, 0])
    return panel


@lru_cache(maxsize=None)
def sign_inference(wins, nonzero):
    if not nonzero:
        return 0., 1., 1.
    test = binomtest(wins, nonzero, p=.5, alternative="two-sided")
    limits = test.proportion_ci(confidence_level=.95, method="exact")
    return limits.low, limits.high, test.pvalue


def describe(delta):
    lower = int((delta < 0).sum())
    higher = int((delta > 0).sum())
    nonzero = lower + higher
    prob_low, prob_high, p = sign_inference(lower, nonzero)
    mean_pp = float(delta.mean())
    return dict(wins=lower, losses=higher, ties=len(delta)-nonzero, n=len(delta), nonzero=nonzero,
                fraction=lower / nonzero if nonzero else None, prob_low=prob_low, prob_high=prob_high,
                mean_pp=mean_pp, ci_low=None, ci_high=None, median_pp=float(np.median(delta)), p=p,
                lower_001=int((delta < -.01).sum()), higher_001=int((delta > .01).sum()),
                small_mean=int(abs(mean_pp) < .01))


def bootstrap_weights(sample_size, repetitions=20_000):
    """Counts from ordinary, equally probable resampling of entire paired seeds."""
    generator = np.random.default_rng(20261122)
    indices = generator.integers(sample_size, size=(repetitions, sample_size))
    return np.array([np.bincount(row, minlength=sample_size) for row in indices],
                    dtype=float) / sample_size


def intervals(rows, changes, weights):
    # The same seed draws apply to every column. Work on a bounded block of columns.
    for start in range(0, len(rows), 64):
        end = min(start + 64, len(rows))
        means = weights @ np.column_stack(changes[start:end])
        estimates = np.quantile(means, (.025, .975), axis=0)
        for row, (lo, hi) in zip(rows[start:end], estimates.T, strict=True):
            row["ci_low"], row["ci_high"] = lo, hi


def adjust(rows):
    for row, adjusted in zip(rows, holm([r["p"] for r in rows]), strict=True):
        row["p_holm"] = adjusted
        direction = "inconclusive"
        if adjusted < .05:
            direction = "lower" if row["wins"] > row["losses"] else "higher"
        row["direction"] = direction


def classify(rows, fixed_mean):
    """Positive evidence for one alternative overrides unresolved comparisons."""
    if [r["reference"] for r in rows] != list(ALTERNATIVES):
        raise ValueError("Missing, extra or out-of-order direct comparisons")
    better = [str(r["reference"]) for r in rows if r["direction"] == "higher"]
    if better:
        status = "other"
    elif all(r["direction"] == "lower" for r in rows):
        status = "3"
    else:
        status = "unresolved"
    return dict(winner=status, better_than_3=" ".join(better),
                below_fixed_mean=int(fixed_mean < 0), mean_3_frozen_pp=fixed_mean)


def make_tables(panel):
    direct, fixed = [], []
    direct_changes, fixed_changes = [], []
    for key in KEYS:
        info = dict(zip(METADATA, key, strict=True))
        matrix = panel[key]
        series = {mode: matrix[:, i] for i, mode in enumerate(MODES)}
        for alternative in ALTERNATIVES:
            delta = series["rv_3"] - series[f"rv_{alternative}"]
            direct.append(dict(**info, reference=alternative, **describe(delta)))
            direct_changes.append(delta)
        for h in STEPS:
            delta = series[f"rv_{h}"] - series["rv_frozen"]
            fixed.append(dict(**info, hedge=h, **describe(delta)))
            fixed_changes.append(delta)
    if len(direct) != 1920 or len(fixed) != 2560:
        raise ValueError("Unexpected test family size")
    weights = bootstrap_weights(len(SEEDS))
    for rows, changes in ((direct, direct_changes), (fixed, fixed_changes)):
        intervals(rows, changes, weights)
        adjust(rows)

    winners = []
    fixed_three = {tuple(r[f] for f in METADATA): r["mean_pp"] for r in fixed if r["hedge"] == 3}
    for i, key in enumerate(KEYS):
        rows = direct[i*len(ALTERNATIVES):(i+1)*len(ALTERNATIVES)]
        winners.append({**dict(zip(METADATA, key, strict=True)), **classify(rows, fixed_three[key])})
    return direct, fixed, winners


def write(name, rows):
    with NamedTemporaryFile(mode="w", dir=HERE, newline="", delete=False) as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    Path(target.name).replace(HERE / name)


if __name__ == "__main__":
    direct_rows, fixed_rows, winner_rows = make_tables(read_panel(HERE / "pairs.csv"))
    write("summary.csv", fixed_rows)
    write("direct.csv", direct_rows)
    write("winners.csv", winner_rows)
