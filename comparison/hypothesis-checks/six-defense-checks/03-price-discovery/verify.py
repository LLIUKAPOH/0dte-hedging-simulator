# OpenAI Codex (https://openai.com/codex/).
"""Verify independent log-price levels vs the cumulative public-news tape. Prepared with OpenAI Codex."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"01-replay"))
from market_observation import SEEDS, _tapes, FIT, MODEL, PASS, SIGMA, frequency_batch


def verify():
    day = pd.read_csv(HERE/"day_pairs.csv")
    assert len(day)==256*2*2*3 and not day.duplicated(["seed", "gamma", "hedge", "metric"]).any()
    pulse = pd.read_csv(HERE/"impulse_pairs.csv.gz")
    assert len(pulse)==256*2*2*3*3 and not pulse.duplicated(["seed","gamma","hedge","shock","horizon"]).any()
    primary = day.query("gamma==1 and hedge==3 and metric=='mae_bp'").set_index("seed")
    target = pd.read_csv(HERE/"primary_seed.csv").set_index("seed").value.loc[primary.index]
    np.testing.assert_allclose(primary.active-primary.fixed, target, atol=1e-14, rtol=0)
    independent = {}
    seeds = SEEDS[:4]
    news = _tapes(seeds)[0]
    log_value = np.log(100.) + np.cumsum(news.reshape(len(seeds), -1), axis=1).reshape(news.shape)
    for frequency in (1,3):
        ref = frequency_batch(seeds, 1., 1, True, SIGMA, hedge_every=frequency,
                              seasonality=FIT["seasonality"], volatility_model=MODEL, news_pass=PASS)
        actual = (1e4*np.abs(np.log(ref["prices"])-log_value[:, 1:])).mean(axis=(1,2))
        expected = day.query("gamma==1 and hedge==@frequency and metric=='mae_bp'").set_index("seed")
        err = float(np.max(np.abs(actual-expected.active.loc[list(seeds)])))
        if err > 1e-8:
            raise ArithmeticError(err)
        independent[frequency] = err
    probs = []
    for group, block in day.groupby(["gamma", "hedge", "metric"]):
        n = len(block)
        n_lower = int((block.active < block.fixed).sum())
        ci = binomtest(n_lower, n).proportion_ci(method="exact")
        probs.append(dict(zip(("gamma", "hedge", "metric"),group)) |
                     dict(n=n, lower=n_lower, proportion=n_lower/n, lo95=ci.low, hi95=ci.high))
    pd.DataFrame(probs).to_csv(HERE/"direction_intervals.csv", index=False)
    (HERE/"verify.json").write_text(json.dumps(dict(
        canonical_price_vs_cumulated_fundamental_mae_error_bp=independent,
        checked_seeds=seeds, primary_reconstructed=True, complete_full_panels=True), indent=2)+"\n")


if __name__ == "__main__":
    verify()
