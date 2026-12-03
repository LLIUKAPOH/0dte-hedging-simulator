# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Summarize H3 and paired differences between the two dealer timing rules."""
import csv
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
from inference import holm, sign_test

SEEDS = range(89_000_000, 89_000_256)
CLOCKS = ("phase_mean", "open")
STEPS = (1, 5)
MODES = ("fixed", "lag", "current")
CONTRASTS = (("lag", "fixed"), ("current", "fixed"), ("current", "lag"))
THRESHOLD_PP = 0.01


def load_panel(path):
    groups = {(k, clock): {} for k in STEPS for clock in CLOCKS}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = int(row["rv_minutes"]), row["clock"]
            seed = int(row["seed"])
            if key not in groups or seed not in SEEDS or seed in groups[key]:
                raise ValueError(f"Unexpected or duplicate observation for {key}, seed {seed}")
            groups[key][seed] = [float(row[mode]) for mode in MODES]

    panel = {}
    for key, group in groups.items():
        if len(group) != len(SEEDS):
            raise ValueError(f"Incomplete seed cohort for {key}")
        values = np.array([group[seed] for seed in SEEDS])
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"Invalid RV for {key}")
        panel[key] = dict(zip(MODES, values.T, strict=True))
    for mode in MODES:
        np.testing.assert_allclose(panel[1, "open"][mode], panel[1, "phase_mean"][mode],
                                   atol=1e-13, rtol=0)
    return panel


def summarize(panel):
    rng = np.random.default_rng(90617)
    bootstrap_seeds = rng.integers(len(SEEDS), size=(20_000, len(SEEDS)))
    rows = []
    primary = []
    for clock in CLOCKS:
        for step in STEPS:
            values = panel[step, clock]
            for active, reference in CONTRASTS:
                delta = values[active] - values[reference]
                signed = sign_test(delta)
                lower = signed["statistic"]
                higher = signed["n"] - lower
                lower_ci, upper_ci = np.quantile(delta[bootstrap_seeds].mean(axis=1), [.025, .975])
                row = dict(rv_minutes=step, clock=clock, contrast=f"{active}-{reference}",
                           n=len(delta), lower=lower, higher=higher, ties=signed["ties"],
                           lower_001=int(np.count_nonzero(delta < -THRESHOLD_PP)),
                           higher_001=int(np.count_nonzero(delta > THRESHOLD_PP)),
                           fraction_lower_among_nonties=signed["effect"],
                           fraction_low=signed["ci95"][0], fraction_high=signed["ci95"][1],
                           mean_pp=float(delta.mean()), mean_low_pp=lower_ci, mean_high_pp=upper_ci,
                           alternative=None, p=None, p_holm=None)
                if clock == "phase_mean":
                    row["alternative"] = "two-sided" if reference == "lag" else "more_lower"
                    row["p"] = signed["p"]
                    if reference == "lag" and signed["n"]:
                        row["p"] = binomtest(lower, signed["n"], alternative="two-sided").pvalue
                    primary.append(row)
                rows.append(row)
    assert len(primary) == 6
    for row, adjusted in zip(primary, holm([r["p"] for r in primary]), strict=True):
        row["p_holm"] = adjusted
    return rows


def main():
    rows = summarize(load_panel(HERE / "pairs.csv"))
    with NamedTemporaryFile(dir=HERE, mode="w", newline="", delete=False) as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    Path(out.name).replace(HERE / "summary.csv")


if __name__ == "__main__":
    main()
