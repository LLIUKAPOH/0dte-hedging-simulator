# OpenAI Codex (https://openai.com/codex/).
"""Summarize three-minute hedge experiments from seed-level RVs. Prepared with OpenAI Codex."""
import csv
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
from inference import holm

SEEDS = range(47_000_000, 47_000_256)
MODES = ("frozen", "sync", "stagger")
GAMMAS = (1, -1)
STEPS = (3, 5)
COVERAGES = ("full", "equal")
CONTRASTS = (("sync", "frozen"), ("stagger", "frozen"), ("stagger", "sync"))


def offsets(step):
    return (*map(str, range(step)), "pooled")


def load_panel(path):
    panel = {}
    with path.open(newline="") as src:
        for row in csv.DictReader(src):
            key = (int(row["gamma"]), int(row["rv_minutes"]), row["coverage"], row["offset"])
            seed = int(row["seed"])
            cell = panel.setdefault(key, {})
            if seed in cell:
                raise ValueError(f"Repeated seed {seed} in {key}")
            cell[seed] = [float(row[m]) for m in MODES]
    expected = {(g, k, c, f) for g in GAMMAS for k in STEPS for c in COVERAGES for f in offsets(k)}
    if set(panel) != expected:
        raise ValueError("Missing or unexpected gamma, RV step, coverage or offset")
    seed_set = set(SEEDS)
    matrices = {}
    for key, cell in panel.items():
        if set(cell) != seed_set:
            raise ValueError(f"Incomplete or unexpected seed cohort in {key}")
        values = np.array([cell[seed] for seed in SEEDS])
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"Invalid RV in {key}")
        matrices[key] = values
    for gamma in GAMMAS:
        for step in STEPS:
            for coverage in COVERAGES:
                phases = [matrices[gamma, step, coverage, str(j)] for j in range(step)]
                np.testing.assert_allclose(matrices[gamma, step, coverage, "pooled"],
                                           np.mean(phases, axis=0), rtol=0, atol=1e-13)
    # Fixed holdings are crossed outside the auction, so fixed-control paths coincide.
    for step in STEPS:
        for coverage in COVERAGES:
            for offset in offsets(step):
                np.testing.assert_allclose(matrices[1, step, coverage, offset][:, 0],
                                           matrices[-1, step, coverage, offset][:, 0],
                                           rtol=0, atol=1e-13)
    return matrices


def summarize(panel):
    rows, primary_rows = [], []
    for gamma in GAMMAS:
        for step in STEPS:
            for coverage in COVERAGES:
                for offset in offsets(step):
                    values = panel[gamma, step, coverage, offset]
                    for active, reference in CONTRASTS:
                        delta = values[:, MODES.index(active)] - values[:, MODES.index(reference)]
                        lower = int((delta < 0).sum())
                        higher = int((delta > 0).sum())
                        ties = int((delta == 0).sum())
                        n = len(delta)
                        if (lower + higher + ties != n) or n != len(SEEDS):
                            raise ValueError("Unexpected sample size")
                        row = dict(gamma=gamma, rv_minutes=step, coverage=coverage, offset=offset,
                                   contrast=f"{active}-{reference}", n=n, lower=lower, higher=higher,
                                   ties=ties, lower_001=int((delta < -.01).sum()),
                                   higher_001=int((delta > .01).sum()), mean_pp=float(delta.mean()),
                                   p=None, p_holm=None)
                        if (step == 5 and coverage == "full" and offset in ("0", "pooled")
                                and (active, reference) == ("sync", "frozen")):
                            successes = lower if gamma == 1 else higher
                            row["p"] = binomtest(successes, n, p=.5, alternative="greater").pvalue
                            primary_rows.append(row)
                        rows.append(row)
    if len(rows) != 120 or len(primary_rows) != 4:
        raise ValueError("Unexpected number of summarized or primary comparisons")
    for row, adjusted in zip(primary_rows, holm([r["p"] for r in primary_rows]), strict=True):
        row["p_holm"] = adjusted
    return rows


def main():
    rows = summarize(load_panel(HERE / "pairs.csv"))
    with NamedTemporaryFile(mode="w", dir=HERE, delete=False, newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    Path(out.name).replace(HERE / "summary.csv")


if __name__ == "__main__":
    main()
