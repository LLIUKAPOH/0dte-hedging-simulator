# OpenAI Codex (https://openai.com/codex/).
"""Paired inference for 360 cells and nine depth contrasts. Prepared with OpenAI Codex."""
import csv
import numpy as np
from run import FIELDS, HERE, grid, load_study, sampling, validate

prior = load_study("depth_statistics", "h3-frequency-depth", "summarize.py")


def save(name, rows):
    with (HERE / name).open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    with (HERE / "raw.csv").open(newline="") as source:
        raw = [(float(r["depth"]), int(r["seed"]), int(r["rv_minutes"]),
                *(float(r[k]) for k in FIELDS[3:])) for r in csv.DictReader(source)]
    validate(raw)
    panel = {(d,s,k): np.array(values) for d,s,k,*values in raw}
    draws = np.random.default_rng(20261122).integers(len(grid.SEEDS), size=(20_000, len(grid.SEEDS)))
    cells, ends = [], []
    for k in sampling.STEPS:
        effects = {}
        for d in grid.DEPTHS:
            matrix = np.array([panel[d,s,k] for s in grid.SEEDS])
            effects[d] = matrix[:,1:] - matrix[:,[0]]
            for h, delta in zip(grid.frequency.SCHEDULES, effects[d].T, strict=True):
                cells.append(dict(hedge=h, rv_minutes=k, depth=d, **prior.describe(delta, draws, "greater")))
        change = effects[12.] - effects[.5]
        for h, delta in zip(grid.frequency.SCHEDULES, change.T, strict=True):
            ends.append(dict(hedge=h, rv_minutes=k, depth_from=.5, depth_to=12.,
                             **prior.describe(delta, draws, "two-sided")))
    family = cells + ends
    assert len(family) == 369
    for r, adjusted in zip(family, prior.holm([r["p"] for r in family]), strict=True):
        r["p_holm"] = adjusted
    cutoffs = []
    for h in grid.frequency.SCHEDULES:
        for k in sampling.STEPS:
            series = [r for r in cells if r["hedge"] == h and r["rv_minutes"] == k]
            significant = [r["p_holm"] < .05 and r["wins"] > r["losses"] for r in series]
            first = next((i for i, supported in enumerate(significant) if supported), None)
            stable = next((r["depth"] for i, r in enumerate(series) if all(significant[i:])), None)
            gaps = [] if first is None else [r["depth"] for r, good in zip(series[first:], significant[first:]) if not good]
            cutoffs.append(dict(hedge=h, rv_minutes=k, first=series[first]["depth"] if first is not None else None,
                                sustained=stable, subsequent_failures=" ".join(f"{d:g}" for d in gaps)))
    save("summary.csv", cells)
    save("endpoints.csv", ends)
    save("cutoffs.csv", cutoffs)


if __name__ == "__main__":
    main()
