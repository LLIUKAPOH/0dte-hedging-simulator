# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Paired mixed-sign experiment; run from the project's Python environment."""
import csv
import gzip
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "hedge-frequency-and-rv/h3-clock-checks"))
from phase_replication import mean_session_rv
from market_frequency import simulate_batch as reference
from market_mixed import simulate_batch
from settings import fitted

STEPS = (1, 3, 5, 15)
SEEDS = np.arange(79000000, 79000256)
WEIGHTS = np.linspace(.5, 1.5, 20) / 20
HEADER = ("seed", "p", "net_fraction", "depth", "news", "hedge", "rv_step",
          "rv_open", "rv", "previous", "last", "price_abs_pct", "gross_per_day",
          "abs_net_per_day", "market_volume_per_day", "dealer_pnl_day")


def matrix(seeds, p):
    if p == "neutral":
        plus = np.isin(np.arange(20) % 10, [0, 1, 2, 3, 4])
        plus[10:] = plus[:10][::-1]
        return np.tile(np.where(plus, 1, -1), (len(seeds), 1))
    u = [np.random.default_rng(np.random.SeedSequence(int(s), spawn_key=(79,))).random(20)
         for s in seeds]
    return np.where(np.array(u) < p, 1, -1)


def params(depth, strength):
    fit, model, news_pass = fitted()
    model["news_scale"] *= strength
    return dict(depth=depth, gamma_sign=1, minute_sigma=fit["minute_sigma"],
                seasonality=fit["seasonality"], volatility_model=model, news_pass=news_pass)


def audit(out):
    assert out["cash_error"].max() < 1e-4 and out["shares_error"].max() < 1e-6
    assert all(np.isfinite(v).all() for v in out.values())


def validate():
    for sign in (-1, 1):
        for h in (0, 1, 3, 5, 15):
            kw = dict(params(1, 1), rebalance=bool(h), hedge_every=h or 1)
            seeds = [991, 992]
            a = simulate_batch(seeds, **kw, dealer_signs=matrix(seeds, int(sign == 1)))
            b = reference(seeds, **dict(kw, gamma_sign=sign))
            for key in b:
                np.testing.assert_allclose(a[key], b[key], rtol=0, atol=1e-12)
            np.testing.assert_allclose(a["gross_flow"], abs(b["hedge_flow"]), atol=1e-12)


def rv(r, k):
    phases = [mean_session_rv(r, k, phase, "full") for phase in range(k)]
    return phases[0], np.mean(phases, axis=0)


def panel(job):
    d, strength, start = job
    seeds = SEEDS[start:start+64]
    rows = []
    for p in [0, .25, .5, .75, 1] + (["neutral"] if (d, strength) == (1, 1) else []):
        signs = matrix(seeds, p)
        net = signs @ WEIGHTS
        for h in (0, *STEPS):
            out = simulate_batch(seeds, **params(d, strength), rebalance=bool(h),
                                 hedge_every=h or 1, dealer_signs=signs)
            audit(out)
            r = out["returns"]
            if h == 0:
                frozen = out["prices"]
                frozen_returns = r
            if p == "neutral":
                np.testing.assert_allclose(r, frozen_returns, atol=1e-13, rtol=0)
            price = (100 * abs(out["prices"]/frozen-1)).mean(axis=(1,2))
            columns = [price, out["gross_flow"].sum(axis=2).mean(axis=1),
                       abs(out["hedge_flow"]).sum(axis=2).mean(axis=1),
                       out["volume"].sum(axis=2).mean(axis=1), out["dealer_pnl"].mean(axis=1)]
            inactive = np.ones(390, dtype=bool) if not h else np.arange(390) % h != 0
            assert not np.any(out["gross_flow"][:,:,inactive])
            for k in STEPS:
                metrics = [*rv(r,k), rv(r[:,:,270:330],k)[1], rv(r[:,:,330:],k)[1], *columns]
                rows.extend((s,p,f,d,strength,h,k,*v) for s,f,*v in zip(seeds,net,*metrics))
    return rows


if __name__ == "__main__":
    validate()
    jobs = [(d,n,i) for d in (.5,1,2,6) for n in (.5,1,2) for i in range(0,256,64)]
    with gzip.open(HERE/"pairs.tmp.gz", "wt") as f, ProcessPoolExecutor(4) as pool:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        for i, rows in enumerate(pool.map(panel, jobs),1):
            writer.writerows(rows)
            print(f"{i}/{len(jobs)}", flush=True)
    (HERE/"pairs.tmp.gz").replace(HERE/"pairs.csv.gz")
