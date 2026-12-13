# Code prepared with OpenAI Codex (https://openai.com/codex/).
# Reuses the paired simulations and tape readers in ../market_observation.py.
"""Descriptive extension of the frozen v5 dealer order replay."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from market_observation import SEEDS, _tapes, baseline_audit, interval_row, rv, simulate


def run():
    data = _tapes(SEEDS)
    with np.load(HERE.parent / "donor_orders.npz") as archive:
        np.testing.assert_array_equal(archive["seeds"], SEEDS)
        tape = archive["shares"]
    np.testing.assert_array_equal(simulate(data, 1., -1, 1)[1], tape)

    panels = []
    for depth in (0.75, 1.5):
        fixed = simulate(data, depth, -1, 0)
        natural = simulate(data, depth, -1, 1)
        replay = simulate(data, depth, -1, 0, replay=tape)
        np.testing.assert_array_equal(replay[1], tape)
        for interval, path in ((0, fixed), (1, natural)):
            baseline_audit(SEEDS[:4], data, depth, -1, interval, path)
        for step in (1, 5):
            panels.append(pd.DataFrame(dict(seed=SEEDS, depth=depth, rv_step=step,
                                            fixed=rv(fixed[0], step), natural=rv(natural[0], step),
                                            replay=rv(replay[0], step))))
    pairs = pd.concat(panels, ignore_index=True)
    pairs.to_csv(HERE / "pairs.csv", index=False)
    summaries = []
    for step, rows in pairs.groupby("rv_step"):
        indexed = rows.set_index(["seed", "depth"])
        contrasts = {}
        for name in ("natural", "replay"):
            effects = (indexed[name] - indexed.fixed).unstack()
            contrasts[name] = effects[0.75] - effects[1.5]
        contrasts["natural_minus_replay"] = contrasts["natural"] - contrasts["replay"]
        for name, values in contrasts.items():
            summaries.append(dict(rv_step=step, contrast=name, **interval_row(values)))
    pd.DataFrame(summaries).to_csv(HERE / "summary.csv", index=False)


if __name__ == "__main__":
    run()
