# OpenAI Codex (https://openai.com/codex/).
"""Prespecified, seed-paired inference for six contrasts. Prepared with OpenAI Codex."""
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
from inference import holm, sign_test


def read_panel(path):
    with path.open(newline="") as source:
        rows = sorted(csv.DictReader(source), key=lambda row: int(row["seed"]))
    if [int(row["seed"]) for row in rows] != list(range(45_000_000, 45_000_256)):
        raise ValueError(f"Missing, duplicate or unexpected seed in {path}")
    values = {name: np.array([float(row[name]) for row in rows])
              for name in rows[0] if name != "seed"}
    if any(not np.all(np.isfinite(column)) for column in values.values()):
        raise ValueError(f"Nonfinite RV in {path}")
    return values


def summarize():
    panel = read_panel(HERE / "raw.csv")
    panel.update(read_panel(HERE / "mechanism" / "raw.csv"))
    for k in (5, 15):
        np.testing.assert_array_equal(panel[f"rv_filtered_{k}"], panel[f"rv_{k}"])
    contrasts = [("rv_1", "rv_frozen"), ("rv_5", "rv_frozen"), ("rv_15", "rv_frozen"),
                 ("rv_5", "rv_1"), ("rv_15", "rv_1"), ("rv_filtered_1", "rv_1")]
    bootstrap = np.random.default_rng(20261122).integers(0, 256, (20_000, 256))
    rows = []
    for first, second in contrasts:
        difference = panel[first] - panel[second]
        signs = sign_test(difference)
        low, high = np.quantile(difference[bootstrap].mean(axis=1), [.025, .975])
        rows.append(dict(first=first, second=second, lower_rv=signs["statistic"], nonzero=signs["n"],
                         ties=signs["ties"], fraction=signs["effect"],
                         fraction_ci_low=signs["ci95"][0], fraction_ci_high=signs["ci95"][1],
                         mean_pp=difference.mean(), mean_ci_low=low, mean_ci_high=high,
                         median_pp=np.median(difference), p=signs["p"]))
    for row, adjusted in zip(rows, holm([row["p"] for row in rows]), strict=True):
        row["p_holm"] = adjusted
    with (HERE / "summary.csv").open("w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    summarize()
