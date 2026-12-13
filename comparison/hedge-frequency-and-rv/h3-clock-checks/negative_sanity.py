# OpenAI Codex (https://openai.com/codex/).
"""Negative dealer gamma diagnostics. Generated with OpenAI Codex."""
from collections import defaultdict

import numpy as np
from phase_replication import OLD, atomic_csv, driver, mean_session_rv
from market_frequency import OPTION_UNITS


def run():
    fit, model, news_pass = driver.fitted()
    settings = dict(gamma_sign=-1, minute_sigma=fit["minute_sigma"],
                    seasonality=fit["seasonality"], volatility_model=model, news_pass=news_pass)
    cells = ((5, 15), (3, 3), (1, 1))
    differences = defaultdict(list)
    tails = defaultdict(list)
    for start in range(0, len(OLD), 64):
        seeds = OLD[start:start+64]
        fixed = driver.checked_batch(seeds, None, dict(depth=1, **settings))["returns"]
        for h, k in cells:
            active = driver.checked_batch(seeds, h, dict(depth=1, **settings))["returns"]
            for coverage in ("full", "equal"):
                ds = []
                for offset in range(k):
                    delta = (mean_session_rv(active, k, offset, coverage)
                             - mean_session_rv(fixed, k, offset, coverage))
                    differences[h, k, coverage, str(offset)].extend(delta)
                    ds.append(delta)
                differences[h, k, coverage, "pooled"].extend(np.mean(ds, axis=0))
        for depth in (.5, 12):
            for mode in ("frozen", "sync"):
                batch = driver.checked_batch(seeds, None if mode == "frozen" else 1,
                                             dict(depth=depth, **settings))
                returns = batch["returns"]
                prices = batch["prices"]
                assert np.isfinite(prices).all() and prices.min() > 0
                max_order = np.abs(batch["hedge_flow"]).max()
                assert max_order <= OPTION_UNITS + 1e-10
                tails[depth, mode].append((np.abs(100 * returns), (100*np.sqrt((returns**2).sum(axis=-1))),
                                           prices.min(), prices.max(), max_order, batch["cash_error"].max(),
                                           batch["shares_error"].max()))
    phrows = []
    for (h, k, coverage, offset), ds in differences.items():
        d = np.array(ds)
        assert len(d) == len(OLD) and np.isfinite(d).all()
        phrows.append((h, k, coverage, offset, len(d), (d<0).sum(), (d==0).sum(),
                       (d>0).sum(), (d<-.01).sum(), (d>.01).sum(), d.mean(), np.median(d)))
    atomic_csv("negative_phases.csv", ["hedge","step","coverage","offset","n","lower","ties","higher",
                                       "lower_001","higher_001","mean_pp","median_pp"], phrows)
    tailrows = []
    for (depth, mode), batches in tails.items():
        minutes = np.concatenate([b[0] for b in batches])
        rv = np.concatenate([b[1] for b in batches])
        assert minutes.shape == (len(OLD), 3, 390) and rv.shape == (len(OLD), 3)
        tailrows.append((depth, mode, minutes.size, *np.quantile(minutes, [.5,.99,.999,1]),
                         (minutes>1).sum(), (minutes>1).any(axis=(1,2)).sum(), rv.size,
                         *np.quantile(rv,[.5,.99,1]), min(b[2] for b in batches),
                         *(max(b[i] for b in batches) for i in range(3,7))))
    atomic_csv("negative_tails.csv", ["depth","mode","minutes","abs_pct_q50","abs_pct_q99","abs_pct_q999",
                                      "abs_pct_max","minutes_over_1pct","seeds_over_1pct","days","rv_q50",
                                      "rv_q99","rv_max","min_price","max_price","max_abs_hedge_order",
                                      "max_cash_error","max_shares_error"], tailrows)


if __name__ == "__main__":
    run()
