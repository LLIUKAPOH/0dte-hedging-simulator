# OpenAI Codex (https://openai.com/codex/).
"""Compare frozen v4 and v5 hypothesis effects using the identical seed blocks.

Generated with OpenAI Codex, 2026-11-22. Definitions follow PROTOCOL.md and
inference.py. Confidence intervals describe change between model versions,
conditional on the fitted parameters. They resample entire matched seeds.
"""
import argparse
import csv
from itertools import product
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SEEDS = tuple(range(20261122, 20261186))
DEPTHS = (.5, .75, 1., 1.5, 2.)
HYPOTHESES = ("H1_day", "H2_last_hour", "H3_positive_gamma")
SIGNS = ((-1, "negative"), (0, "tie"), (1, "positive"))
BOOT_SEED = 713905
BOOT_DRAWS = 20_000


def load_release(folder):
    """Require the full preregistered grid. Row order in the CSV is immaterial."""
    expected = set(product(SEEDS, DEPTHS, (-1, 1), (0, 1)))
    grid = {}
    with (folder/"replications.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            key = int(row["seed"]), float(row["depth"]), int(row["gamma"]), int(row["dynamic"])
            if key not in expected or key in grid:
                raise ValueError(f"{folder}: unexpected or duplicate scenario {key}")
            day, previous, last, change = (float(row[k]) for k in ("day","previous","last","hour_change"))
            if not np.isfinite([day, previous, last, change]).all() or min(day, previous, last) < 0:
                raise ValueError(f"{folder}: invalid realized volatility at {key}")
            if not np.isclose(last-previous, change, rtol=1e-11, atol=1e-13):
                raise ValueError(f"{folder}: inconsistent hour contrast at {key}")
            grid[key] = (day, last-previous)
    if grid.keys() != expected:
        raise ValueError(f"{folder}: {len(expected-grid.keys())} missing seed/scenario rows")

    def dynamic_minus_frozen(depth, gamma):
        dynamic = np.array([grid[s,depth,gamma,1] for s in SEEDS])
        frozen = np.array([grid[s,depth,gamma,0] for s in SEEDS])
        return dynamic-frozen

    low_minus_high = dynamic_minus_frozen(.5,-1) - dynamic_minus_frozen(2.,-1)
    effects = dict(zip(HYPOTHESES, (low_minus_high[:,0], low_minus_high[:,1],
                                    dynamic_minus_frozen(1.,1)[:,0])))
    summary = json.loads((folder/"tests.json").read_text())
    if summary["configurations"] != 20 or summary["replications_per_configuration"] != len(SEEDS):
        raise ValueError(f"{folder}: tests.json design differs from the original protocol")
    tests = summary["tests"]
    if set(tests) != set(HYPOTHESES):
        raise ValueError(f"{folder}: unexpected hypothesis names")
    for h, vector in effects.items():
        row = tests[h]
        ties = np.count_nonzero(vector==0) if h == HYPOTHESES[2] else 0
        if row["n"] != len(vector)-ties or (h == HYPOTHESES[2] and row["ties"] != ties):
            raise ValueError(f"{folder}: inconsistent sample size for {h}")
        value = estimate(h, vector)
        if (np.isnan(value) and row["effect"] is not None) or (np.isfinite(value) and
                (row["effect"] is None or not np.isclose(value, row["effect"], rtol=1e-11, atol=1e-13))):
            raise ValueError(f"{folder}: saved effect does not match replication rows for {h}")
        p = row["p_holm"]
        if not 0 <= p <= 1 or not isinstance(row["reject"], bool) or row["reject"] != (p < .05):
            raise ValueError(f"{folder}: invalid saved Holm decision for {h}")
    return effects, tests


def estimate(hypothesis, vector):
    """H3 counts negative effects among nontied seeds separately per version."""
    if hypothesis != HYPOTHESES[2]:
        return vector.mean(axis=-1)
    denom = (vector != 0).sum(axis=-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (vector < 0).sum(axis=-1)/denom


def comparison(old, new):
    old_effects, old_tests = old
    new_effects, new_tests = new
    draws = np.random.default_rng(BOOT_SEED).integers(len(SEEDS), size=(BOOT_DRAWS,len(SEEDS)))
    output = []
    for h in HYPOTHESES:
        old_vector, new_vector = old_effects[h], new_effects[h]
        a, b = estimate(h, old_vector), estimate(h, new_vector)
        diff = estimate(h,new_vector[draws]) - estimate(h,old_vector[draws])
        valid = np.isfinite(diff)
        lo, hi = np.quantile(diff[valid],[.025,.975]) if valid.any() else (np.nan,np.nan)
        r4, r5 = old_tests[h], new_tests[h]
        row = dict(hypothesis=h, units="fraction negative among nonzero" if h==HYPOTHESES[2] else "RV percentage points",
                   paired_seeds=len(SEEDS), effective_n_v4=r4["n"], effective_n_v5=r5["n"],
                   effect_v4=a, effect_v5=b, difference_v5_minus_v4=b-a,
                   paired_ci95_low=lo, paired_ci95_high=hi, paired_ci_method="percentile bootstrap by seed",
                   bootstrap_draws=BOOT_DRAWS, bootstrap_valid=int(valid.sum()), bootstrap_seed=BOOT_SEED,
                   p_holm_v4=r4["p_holm"], p_holm_v5=r5["p_holm"], reject_v4=r4["reject"], reject_v5=r5["reject"],
                   decision_changed=r4["reject"] != r5["reject"])
        for sign4, label4 in SIGNS:
            for sign5, label5 in SIGNS:
                key = f"v4_{label4}_to_v5_{label5}"
                row[key] = (int(np.sum((np.sign(old_vector)==sign4)&(np.sign(new_vector)==sign5)))
                            if h == HYPOTHESES[2] else "")
        output.append(row)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v4", type=Path, default=ROOT/"reference_v4",
                        help="directory with frozen v4 replications.csv and tests.json")
    parser.add_argument("--v5", type=Path, default=ROOT/"results")
    parser.add_argument("--output", type=Path, default=ROOT/"results/comparison.csv")
    args = parser.parse_args()
    rows = comparison(load_release(args.v4), load_release(args.v5))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{args.output}: 3 hypotheses, {len(SEEDS)} matched seeds per release.")


if __name__ == "__main__":
    main()
