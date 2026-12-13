# OpenAI Codex (https://openai.com/codex/).
"""Paired seed-level inference for the locked v5 depth and hedge schedules. OpenAI Codex."""
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
sys.path.insert(0, str(HERE.parents[1] / "depth-and-news/h3-depth-replication"))
from design import GRID, OLD
from inference import holm

DEPTHS = tuple(GRID["v5"])
SEEDS = tuple(range(45_000_000, 45_000_256))
COLUMNS = ("rv_frozen", "rv_1", "rv_5", "rv_15")
CONTRASTS = (("1", "frozen"), ("5", "frozen"), ("15", "frozen"), ("5", "1"), ("15", "1"))


def read_panel():
    values = {}
    with (HERE / "raw.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            key = (float(row["depth"]), int(row["seed"]))
            if key in values:
                raise ValueError(f"Duplicate depth and seed: {key}")
            values[key] = [float(row[name]) for name in COLUMNS]
    keys = {(d, s) for d in DEPTHS for s in SEEDS}
    if values.keys() != keys:
        raise ValueError("Missing or extra depth/seed combinations")
    data = np.array([[values[d, s] for s in SEEDS] for d in DEPTHS])
    if not np.isfinite(data).all() or np.any(data < 0):
        raise ValueError("Invalid realized volatility")
    with (HERE.parent / "h3-frequency" / "raw.csv").open(newline="") as previous:
        rows = sorted(csv.DictReader(previous), key=lambda row: int(row["seed"]))
        if tuple(int(r["seed"]) for r in rows) != SEEDS:
            raise ValueError("Unexpected original seeds")
        original = np.array([[float(r[col]) for col in COLUMNS] for r in rows])
    np.testing.assert_array_equal(data[DEPTHS.index(1.)], original)
    return {col: data[:, :, i] for i, col in enumerate(COLUMNS)}


def describe(delta, resamples, alternative):
    wins = int((delta < 0).sum())
    n = int(np.count_nonzero(delta))
    # binomtest.proportion_ci must use a two-sided test object for two-sided coverage.
    if n:
        probability_ci = binomtest(wins, n).proportion_ci(.95, method="exact")
        prob_low, prob_high = probability_ci.low, probability_ci.high
        fraction = wins / n
        p = float(binomtest(wins, n, .5, alternative=alternative).pvalue)
    else:
        fraction, prob_low, prob_high, p = None, 0., 1., 1.
    intervals = np.quantile(delta[resamples].mean(axis=1), [.025, .975])
    return dict(wins=wins, losses=n-wins, ties=len(delta)-n, n=len(delta), nonzero=n,
                fraction=fraction, prob_low=prob_low, prob_high=prob_high,
                mean_pp=delta.mean(), ci_low=intervals[0], ci_high=intervals[1],
                median_pp=np.median(delta), p=p)


def find_cutoffs(summary):
    rows = []
    for name, depths in [("full_40", DEPTHS), ("original_14", OLD)]:
        for first, second in CONTRASTS:
            if second != "frozen":
                continue
            contrast = first + "-" + second
            data = [r for r in summary if r["contrast"] == contrast and r["depth"] in depths]
            supported = [r["direction"] == "first_lower" for r in data]
            idx = next((i for i, good in enumerate(supported) if good), None)
            stable = next((i for i in range(len(data)) if all(supported[i:])), None)
            first_win = next((r for r in data if r["wins"] > r["losses"]), None)
            later_failures = [r["depth"] for r, good in zip(data[idx:], supported[idx:])
                              if not good] if idx is not None else []
            chosen = data[-1] if idx is None else data[idx]
            rows.append(dict(grid=name, contrast=contrast,
                             first_majority_depth=first_win["depth"] if first_win else None,
                             first_supported_depth=data[idx]["depth"] if idx is not None else None,
                             first_sustained_depth=data[stable]["depth"] if stable is not None else None,
                             later_failures=" ".join(f"{d:g}" for d in later_failures),
                             reported_depth=chosen["depth"], **{
                                 k: chosen[k] for k in ("wins", "nonzero", "ties", "fraction", "p_holm",
                                                         "mean_pp", "ci_low", "ci_high")}))
    return rows


def save(name, rows):
    with (HERE / name).open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    panel = read_panel()
    resamples = np.random.default_rng(20261122).integers(0, len(SEEDS), size=(20_000, len(SEEDS)))
    summary, endpoints = [], []
    for first, second in CONTRASTS:
        delta = panel["rv_" + first] - panel["rv_" + second]
        alternative = "greater" if second == "frozen" else "two-sided"
        contrast = f"{first}-{second}"
        for depth, values in zip(DEPTHS, delta, strict=True):
            summary.append(dict(depth=depth, contrast=contrast,
                                **describe(values, resamples, alternative)))
        if second == "1":
            change = delta[DEPTHS.index(12.)] - delta[DEPTHS.index(.5)]
            endpoints.append(dict(contrast=contrast, depth_from=.5, depth_to=12.,
                                  **describe(change, resamples, "two-sided")))
    tests = summary + endpoints
    if len(tests) != 202:
        raise ValueError("Unexpected number of prespecified tests")
    for r, adjusted in zip(tests, holm([r["p"] for r in tests]), strict=True):
        r["p_holm"] = adjusted
        if adjusted < .05:
            r["direction"] = "first_lower" if r["wins"] > r["losses"] else "first_higher"
        else:
            r["direction"] = "inconclusive"
    summary.sort(key=lambda row: row["depth"])
    save("summary.csv", summary)
    save("cutoffs.csv", find_cutoffs(summary))
    save("endpoints.csv", endpoints)


if __name__ == "__main__":
    main()
