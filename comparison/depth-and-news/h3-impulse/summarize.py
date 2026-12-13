# OpenAI Codex (https://openai.com/codex/).
"""Paired impulse-response estimates following PLAN.md. Prepared with OpenAI Codex."""
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
from inference import holm

HORIZON = 120
CUTOFF = 0.05
WINDOWS = [(1, 5), (6, 30), (31, 60), (61, 119)]


def write_rows(name, rows):
    with (HERE / name).open("w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def trajectory_metrics(path):
    magnitude = np.abs(path)
    above = magnitude > CUTOFF
    # Lag zero always exceeds the cutoff. T=120 encodes right censoring.
    settling = 1 + int(np.flatnonzero(above)[-1])
    first_quiet = next((t for t in range(1, HORIZON - 4) if not above[t:t+5].any()), HORIZON)
    reversals = above[:-1] & above[1:] & (np.signbit(path[:-1]) != np.signbit(path[1:]))
    metrics = dict(settling=settling, censored=int(settling == HORIZON), first_quiet=first_quiet,
                   rebound=int(first_quiet < HORIZON and above[first_quiet+5:].any()),
                   rms=np.sqrt(np.mean(path[1:]**2)), reversals=int(reversals.sum()))
    for lo, hi in WINDOWS:
        metrics[f"rms_{lo}_{hi}"] = np.sqrt(np.mean(path[lo:hi+1]**2))
    return metrics


def summarize():
    with np.load(HERE / "paths.npz", allow_pickle=False) as data:
        returns = data["returns"]
        seeds = data["seeds"]
        recorded_rules = list(data["rules"])
        signs = list(data["signs"])
        amplitude = data["amplitude"]
    np.testing.assert_array_equal(seeds, np.arange(45_000_000, 45_000_256))
    assert len(set(recorded_rules)) == 2 and set(signs) == {-1, 0, 1}
    assert returns.shape == (len(seeds), 2, 3, HORIZON) and np.isfinite(returns).all()
    assert amplitude.shape == seeds.shape and np.all(amplitude > 0)
    curves, individual, groups, contrasts = [], [], [], []
    rng = np.random.default_rng(20261122)
    resamples = rng.integers(0, len(seeds), (20_000, len(seeds)))
    for label, sign in [("positive", 1), ("negative", -1)]:
        both = {}
        initial = []
        for rule, raw in [("ordinary", "observed"), ("filtered", "filtered")]:
            r = returns[:, recorded_rules.index(raw)]
            response = r[:, signs.index(sign)] - r[:, signs.index(0)]
            initial.append(response[:, 0])
            assert np.all(sign * response[:, 0] > 0)
            norm = response / np.abs(response[:, :1])
            records = [trajectory_metrics(path) for path in norm]
            for seed, first, values in zip(seeds, response[:, 0], records, strict=True):
                individual.append(dict(seed=seed, sign=label, rule=rule, initial_return=first, **values))
            columns = {key: np.array([row[key] for row in records]) for key in records[0]}
            both[rule] = columns
            settling = columns["settling"]
            first = columns["first_quiet"]
            group = dict(sign=label, rule=rule, n=len(seeds), settling_median=np.median(settling),
                         settling_q25=np.quantile(settling,.25), settling_q75=np.quantile(settling,.75),
                         settling_mean=settling.mean(), censored=columns["censored"].sum(),
                         first_quiet_median=np.median(first), any_quiet=(first < HORIZON).sum(),
                         rebound=columns["rebound"].sum(), any_reversal=(columns["reversals"]>0).sum(),
                         rms_median=np.median(columns["rms"]), rms_mean=columns["rms"].mean())
            for lo, hi in WINDOWS:
                name = f"rms_{lo}_{hi}"
                group[name + "_median"] = np.median(columns[name])
            groups.append(group)
            for lag, (med, mean, signed) in enumerate(zip(np.median(np.abs(norm), axis=0),
                                                          np.mean(np.abs(norm), axis=0),
                                                          np.median(norm, axis=0), strict=True)):
                curves.append(dict(sign=label,rule=rule,lag=lag,median_abs_norm=med,
                                   mean_abs_norm=mean,median_signed_norm=signed))
        np.testing.assert_allclose(initial[0], initial[1], rtol=1e-11, atol=1e-15)
        for metric, tol in [("settling", 0), ("rms", 1e-9)]:
            difference = both["ordinary"][metric] - both["filtered"][metric]
            plus = int((difference > tol).sum())
            minus = int((difference < -tol).sum())
            ties = len(seeds) - plus - minus
            ci = np.quantile(difference[resamples].mean(axis=1), [.025,.975])
            p = binomtest(plus, plus+minus).pvalue if plus+minus else 1.
            contrasts.append(dict(sign=label,metric=metric,larger_with_reaction=plus,
                                  smaller_with_reaction=minus,ties=ties,median_difference=np.median(difference),
                                  mean_difference=difference.mean(),ci_low=ci[0],ci_high=ci[1],p=p))
    for row, adjusted in zip(contrasts, holm([r["p"] for r in contrasts]), strict=True):
        row["p_holm"] = adjusted
    write_rows("per_seed.csv", individual)
    write_rows("curves.csv", curves)
    write_rows("summary.csv", groups)
    write_rows("paired.csv", contrasts)


if __name__ == "__main__":
    summarize()
