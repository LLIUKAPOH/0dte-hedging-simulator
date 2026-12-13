# OpenAI Codex (https://openai.com/codex/).
"""Signed replay of a depth-1 hedge tape at all depths. Prepared with OpenAI Codex."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from market_observation import SEEDS, _tapes, simulate, rv, interval_row, baseline_audit

HERE = Path(__file__).resolve().parent


def run():
    data = _tapes(SEEDS)
    donor = simulate(data, 1., -1, 1)
    tape = donor[1]
    panels, audit, effects = [], {}, {}
    for depth in (.5, 1., 2.):
        frozen = simulate(data, depth, -1, 0)
        natural = donor if depth == 1 else simulate(data, depth, -1, 1)
        replay = simulate(data, depth, -1, 0, replay=tape)
        np.testing.assert_array_equal(replay[1], tape)
        if depth == 1.:
            for i in range(3):
                np.testing.assert_array_equal(replay[i], donor[i])
        for h, result in ((1, natural), (0, frozen)):
            audit[f"D{depth}_hedge{h}"] = baseline_audit(SEEDS[:4], data, depth, -1, h, result)
        for k in (1, 5):
            fix, dyn, transport = (rv(x[0], k) for x in (frozen, natural, replay))
            effects[depth, k] = (dyn-fix, transport-fix)
            panels.append(pd.DataFrame(dict(seed=SEEDS, depth=depth, rv_step=k, fixed=fix,
                                            natural=dyn, replay=transport)))
    pd.concat(panels).to_csv(HERE/"pairs.csv", index=False)
    summaries, contrasts = [], []
    for k in (1, 5):
        natural, replay = np.asarray(effects[.5, k])-effects[2., k]
        table = dict(natural=natural, replay=replay, natural_minus_replay=natural-replay)
        contrasts.append(pd.DataFrame(dict(seed=SEEDS, rv_step=k, **table)))
        for name, x in table.items():
            summaries.append(dict(contrast=name, rv_step=k, **interval_row(x),
                                  below_minus_001=int((x<-.01).sum()),
                                  above_plus_001=int((x>.01).sum())))
        if k == 1:
            pd.DataFrame(dict(seed=SEEDS, value=natural-replay)).to_csv(
                HERE/"primary_seed.csv", index=False)
    pd.concat(contrasts).to_csv(HERE/"contrasts_by_seed.csv", index=False)
    pd.DataFrame(summaries).to_csv(HERE/"summary.csv", index=False)
    np.savez_compressed(HERE/"donor_orders.npz", seeds=SEEDS, shares=tape)
    audit.update(all_depths_replay_exact=True, depth1_full_path_identity=True,
                 donor_tape_shape=list(tape.shape))
    (HERE/"audit.json").write_text(json.dumps(audit, indent=2)+"\n")


if __name__ == "__main__":
    run()
