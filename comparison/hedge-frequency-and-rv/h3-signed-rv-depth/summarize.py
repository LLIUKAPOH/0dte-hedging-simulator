# OpenAI Codex (https://openai.com/codex/).
"""Exact signed-pair inference on the extended v5 grid. Generated with OpenAI Codex."""
import csv
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from run import DEPTHS, HERE, SEEDS, SIGNS, STEPS, read_panel

spec = spec_from_file_location("paired_inference", HERE.parent / "h3-frequency-depth/summarize.py")
prior = module_from_spec(spec)
spec.loader.exec_module(prior)


def direction(row, adjusted):
    if adjusted >= .05:
        return "inconclusive"
    return "lower" if row["wins"] > row["losses"] else "higher"


def summarize(panel):
    seed_count = len(SEEDS)
    draws = np.random.default_rng(20261122).integers(seed_count, size=(20_000, seed_count))
    cells = []
    for g in SIGNS:
        for d in DEPTHS:
            for k in STEPS:
                matrix = np.array([panel[g, d, s, k] for s in SEEDS])
                paired = matrix[:, 1:] - matrix[:, [0]]
                for h, delta in zip(STEPS, paired.T, strict=True):
                    stats = prior.describe(delta, draws, "two-sided")
                    cells.append(dict(gamma=g, depth=d, hedge=h, rv_minutes=k, **stats))
    if len(cells) != 1280:
        raise ValueError("Unexpected size of hypothesis family")
    for row, adjusted in zip(cells, prior.holm([r["p"] for r in cells]), strict=True):
        row["p_holm"] = adjusted
        row["direction"] = direction(row, adjusted)
    return cells


if __name__ == "__main__":
    cells = summarize(read_panel())
    with NamedTemporaryFile(mode="w", newline="", dir=HERE, delete=False) as target:
        writer = csv.DictWriter(target, fieldnames=list(cells[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(cells)
    Path(target.name).replace(HERE / "summary.csv")
