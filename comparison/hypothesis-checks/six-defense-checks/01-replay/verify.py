# OpenAI Codex (https://openai.com/codex/).
"""Independent v5 ledger replay and integrity checks on saved pairs. Prepared with OpenAI Codex."""
import json
from pathlib import Path
from types import FunctionType

import numpy as np
import pandas as pd

from market_observation import SEEDS, FIT, MODEL, PASS, SIGMA, simulate_batch
from market import _clearing_orders

HERE = Path(__file__).resolve().parent


def verify():
    pairs = pd.read_csv(HERE/"pairs.csv")
    assert not pairs.duplicated(["depth", "rv_step", "seed"]).any()
    assert set(pairs.seed)==set(SEEDS) and len(pairs)==256*3*2
    x = pairs.query("rv_step==1").set_index(["depth", "seed"])
    h1 = ((x.natural-x.replay).loc[.5]-(x.natural-x.replay).loc[2.]).sort_index()
    np.testing.assert_allclose(h1, pd.read_csv(HERE/"primary_seed.csv").set_index("seed").value.loc[h1.index],
                               atol=1e-14, rtol=0)
    with np.load(HERE/"donor_orders.npz") as archive:
        np.testing.assert_array_equal(archive["seeds"], SEEDS)
        tape = archive["shares"][:4]
    weights = np.linspace(.5, 1.5, 20)/20
    audits = {}
    for depth in (.5, 1., 2.):
        index = 0

        def clearing(intercept, slopes, orders):
            nonlocal index
            day, m = divmod(index, 390)
            index += 1
            orders[:, -20:] = tape[:, day, m, None]*weights
            return _clearing_orders(intercept, slopes, orders)

        fn = FunctionType(simulate_batch.__code__, dict(simulate_batch.__globals__, _clearing_orders=clearing),
                          argdefs=simulate_batch.__defaults__)
        fn.__kwdefaults__ = simulate_batch.__kwdefaults__
        ref = fn(SEEDS[:4], depth, -1, False, SIGMA, seasonality=FIT["seasonality"],
                 volatility_model=MODEL, news_pass=PASS)
        assert index == 4*390
        target = x.loc[depth, "replay"].loc[list(SEEDS[:4])]
        actual = (100*np.sqrt(np.sum(ref["returns"]**2, axis=-1))).mean(axis=1)
        residual = float(np.max(np.abs(actual-target)))
        if residual > 1e-10:
            raise ArithmeticError(residual)
        assert np.max(ref["cash_error"]) < 1e-4 and np.max(ref["shares_error"]) < 1e-6
        audits[depth] = residual
    (HERE/"verify.json").write_text(json.dumps(dict(
        max_abs_replay_rv_error_pp_by_depth=audits, checked_seeds=SEEDS[:4],
        primary_reconstructed=True, v5_ledger_balances_passed=True), indent=2)+"\n")


if __name__ == "__main__":
    verify()
