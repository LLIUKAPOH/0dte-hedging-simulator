# OpenAI Codex (https://openai.com/codex/).
"""Two isolated policy changes to aggregate baseline v5. Prepared with OpenAI Codex.

The loop follows four-market-checks/01-depth/run.py. All v5 dealer positions
have the same sign, hedge at the same time and have proportional sizes. Their
aggregate order therefore has exactly the same effect as their individual orders.
"""
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from scipy.special import ndtr
from scipy.stats import t

HERE = Path(__file__).resolve().parent
COMP = HERE.parents[2]
sys.path[:0] = [str(COMP / "hedge-frequency-and-rv/h3-current-auction-stress"),
                str(COMP / "hedge-frequency-and-rv/h3-clock-checks")]
from engine import _tapes
from phase_replication import mean_session_rv, driver
from settings import fitted

FIT, MODEL, PASS = fitted()
SIGMA = FIT["minute_sigma"]
N_DAYS, N_MIN = 4, 390
SEEDS = tuple(range(97_361_000, 97_361_256))
EPS_FLOW = 1.e-9


@dataclass
class Path:
    returns: np.ndarray
    flow: np.ndarray
    pre_variance: np.ndarray
    post_error: np.ndarray


def simulate(tapes, depth, sign, *, schedule, signal="native",
             fixed_variance=None, threshold=None):
    """All decisions use the prior mark, causal variance and the current clock."""
    if schedule not in {"fixed", "every", "timer3", "threshold"}:
        raise ValueError("unknown schedule")
    if signal not in {"native", "shared", "opening"} or (signal == "shared") != (fixed_variance is not None):
        raise ValueError("inconsistent signal")
    if schedule == "threshold" and not (threshold is not None and 0 <= threshold <= 650):
        raise ValueError("invalid threshold")
    news, clients = tapes
    n, days, minutes = news.shape
    assert (days, minutes) == (N_DAYS, N_MIN)
    if fixed_variance is not None:
        assert fixed_variance.shape == news.shape
    reaction = np.average(np.linspace(.55, .95, 40), weights=np.linspace(.7, 1.3, 40))
    news_weight = reaction + (1 - reaction) * PASS
    trend_alpha = 2 / (1 + np.linspace(3, 30, 20))
    inv_depth = SIGMA / (100 * depth)
    units = sign * 650.
    gap = np.zeros(n)
    trends = np.zeros((n, 20))
    variance = np.full(n, SIGMA**2)
    returns = np.empty_like(news)
    flows = np.empty_like(news)
    pre_var = np.empty_like(news)
    post_error = np.empty((n, days, minutes - 1))
    for day in range(days):
        moneyness = np.zeros(n)
        opening = fixed_variance[:, day, 0] if signal == "shared" else variance.copy()
        held = -units * ndtr(.5 * np.sqrt(opening * minutes))
        for m in range(minutes):
            pre_var[:, day, m] = variance
            v = variance
            if signal == "shared":
                v = fixed_variance[:, day, m]
            if signal == "opening":
                v = opening
            w = np.sqrt(v * (minutes - m))
            target = -units * ndtr(moneyness / w + .5 * w)
            trade = target - held
            if schedule == "fixed" or (schedule == "timer3" and m % 3 != 0):
                trade[:] = 0.
            elif schedule == "threshold":
                trade = np.where(np.abs(trade) > threshold, trade, 0.)
            held += trade
            shock = news[:, day, m]
            flow = np.tanh(trends).sum(axis=1) + clients[:, day, m] + trade
            move = reaction * gap + news_weight * shock + inv_depth * flow
            returns[:, day, m] = move
            flows[:, day, m] = trade
            gap += shock - move
            moneyness += move
            trends += trend_alpha * (move[:, None] / SIGMA - trends)
            variance = np.maximum(.97 * variance + .03 * move**2, (.05 * SIGMA)**2)
            if m < minutes - 1:
                # Risk evaluated against one common BS convention on each market's
                # actual mark, its newly observed EWMA and time until settlement.
                w_post = np.sqrt(variance * (minutes - 1 - m))
                post_error[:, day, m] = np.abs(held + units * ndtr(moneyness / w_post + .5 * w_post))
    assert np.isfinite(returns).all() and np.isfinite(post_error).all()
    assert np.max(np.abs(flows[:, :, 0])) < EPS_FLOW
    return Path(returns, flows, pre_var, post_error)


def session_rv(path, step, window=slice(None)):
    values = path.returns[:, 1:, window]
    return np.mean([mean_session_rv(values, step, offset, "full") for offset in range(step)], axis=0)


def activity(path):
    flow = np.abs(path.flow[:, 1:])
    return ((flow > EPS_FLOW).sum(axis=2).mean(axis=1),
            flow.sum(axis=2).mean(axis=1),
            path.post_error[:, 1:].mean(axis=(1, 2)))


def paired_summary(values):
    values = np.asarray(values, dtype=float)
    n = len(values)
    center = values.mean()
    radius = t.ppf(.975, n-1) * values.std(ddof=1) / np.sqrt(n)
    return dict(mean=center, lo=center-radius, hi=center+radius,
                lower=int(sum(values < 0)), higher=int(sum(values > 0)), n=n, median=np.median(values))


def reference_audit(hedges):
    seeds = (117, 118, 119)
    tapes = _tapes(seeds)
    audit = []
    for depth, sign in ((.5, -1), (2., -1), (1., 1), (1., -1)):
        for h in hedges:
            params = dict(depth=depth, gamma_sign=sign, minute_sigma=SIGMA, seasonality=FIT["seasonality"],
                          volatility_model=MODEL, news_pass=PASS)
            ref = (driver.reference_batch(seeds, rebalance=bool(h), **params) if h in (0, 1)
                   else driver.checked_batch(seeds, h, params))
            mode = {0:"fixed", 1:"every", 3:"timer3"}[h]
            run = simulate(tapes, depth, sign, schedule=mode)
            diffr = float(np.abs(ref["returns"] - run.returns[:, 1:]).max())
            difff = float(np.abs(ref["hedge_flow"] - run.flow[:, 1:]).max())
            assert diffr < 1e-10 and difff < 1e-5, (depth, sign, diffr, difff)
            audit.append(dict(depth=depth, sign=sign, hedge=h, max_return_error=diffr, max_flow_error=difff))
    return audit
