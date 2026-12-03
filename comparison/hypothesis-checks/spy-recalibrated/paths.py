# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Aggregated v5 clearing with identical standardized random tapes in each pair."""
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np
from scipy.special import ndtr
from scipy.signal import lfilter
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
COMP = HERE.parents[1]
CAL = COMP / "SPY-market-data/minute-moment-calibration"
sys.path[:0] = [str(COMP/"hedge-frequency-and-rv/h3-current-auction-stress"), str(CAL),
                str(COMP/"hypothesis-checks/agent-population-behavior")]
import engine
from calibrate import measure
from population_study import SCENARIOS, STEPS, mean_session_rv

FIT, VOL, RESPONSE = engine.fitted()
FROZEN = json.loads((CAL/"fit_2023Q2.json").read_text())
BASE, Q2 = FROZEN["base"], FROZEN["params"]
SEEDS = tuple(range(48000000,48000256))
TRAIN = tuple(range(93410000,93410256))
DEPTHS = (.5,.75,1.,1.25,1.5,2.,3.,3.125,6.,12.)


@lru_cache(2)
def innovations(seeds):
    shape = (len(seeds),4,390)
    news, clients, activity = (np.empty(shape) for _ in range(3))
    perm = np.empty(shape, dtype=int)
    rho = np.exp(-1/15)
    for i, seed in enumerate(seeds):
        z = np.random.default_rng(seed).standard_normal((4,390,21))
        news[i] = engine.market._news_quantiles(z[:,:,0], VOL["news_df"])
        clients[i] = .32*100/np.sqrt(20)*z[:,:,1:].sum(axis=2)
        ar_rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(2201,)))
        e = ar_rng.standard_normal((4,390))
        e[:,1:] *= np.sqrt(1-rho**2)
        activity[i] = lfilter([1.], [1., -rho], e, axis=1)
        perm_rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(2202,)))
        perm[i] = np.stack([perm_rng.permutation(390) for _ in range(4)])
    return news, clients, activity, perm


def tapes(params, seeds, *, shuffle=False, flat=False):
    news, clients, activity, perm = innovations(seeds)
    scale = engine.market._daily_scales(seeds, VOL["daily_phi"], params["daily_log_sd"])[:,:,None]
    sd = params.get("intraday_sd", 0.)
    if sd:
        ordered = np.take_along_axis(activity, perm, axis=2) if shuffle else activity
        scale = scale*np.exp(sd*ordered-sd**2)
    profile = np.ones(13) if flat else np.asarray(FIT["seasonality"])
    minute = np.repeat(profile/np.sqrt(np.mean(profile**2)),30)*params["minute_sigma"]
    return (np.ascontiguousarray(news*VOL["news_scale"]*minute*scale),
            np.ascontiguousarray(clients*params["client_factor"]*scale))


def paths(tape, params, depth, units, hedge, config=None, news_factor=1., floor=1, current=False):
    """Use the archived positive-gamma solver; signed lagged orders also allow the clock floor."""
    config = config or {}
    nf, nt, _, _ = config.get("population", (40,20,20,20))
    per_agent = config.get("per_agent", False)
    sigma = params["minute_sigma"]
    slopes = 100*depth/sigma*np.linspace(.7,1.3,nf)/(40 if per_agent else nf)
    inv = 1./slopes.sum()
    reaction = np.average(np.linspace(.55,.95,nf), weights=slopes)
    response = reaction+(1-reaction)*RESPONSE
    revert = reaction*config.get("reversion",1.)
    trend = 20./(20 if per_agent else nt)*config.get("trend_factor",1.)
    alpha = 2./(1+np.linspace(*config.get("memory",(3.,30.)),nt))
    news, clients = tape
    n = len(news)
    if current and (units < 0 or floor != 1):
        raise ValueError("Current-price solver requires nonnegative gamma and the ordinary clock")
    if not hedge or (units >= 0 and floor == 1):
        out = np.empty((n,3,390))
        fn, _ = engine._kernel()
        mode = 0 if not hedge else (2 if current else 1)
        status = fn(n, hedge or 1, mode, nt, sigma, inv, revert, response, trend,
                    units, news_factor, 1., alpha, news, clients, out)
        if status:
            raise ArithmeticError(status)
        return out
    # Signed lagged orders; the archived current-price kernel only accepts positive impact.
    out = np.empty((n,3,390))
    variance = np.full(n,sigma**2)
    gap = np.zeros(n)
    trends = np.zeros((n,nt))
    for day in range(4):
        moneyness = np.zeros(n)
        previous_delta = ndtr(.5*np.sqrt(390*variance))
        for m in range(390):
            shock = news[:,day,m]*news_factor
            move = revert*gap + response*shock + inv*(trend*np.tanh(trends).sum(axis=1)+clients[:,day,m])
            if m % hedge == 0:
                w = np.sqrt(variance*max(390-m, floor))
                delta = ndtr(moneyness/w+.5*w)
                move += units*inv*(previous_delta-delta)
                previous_delta = delta
            gap += shock-move
            moneyness += move
            trends += alpha*(move[:,None]/sigma-trends)
            variance = np.maximum(.97*variance+.03*move**2, (.05*sigma)**2)
            if day:
                out[:,day-1,m] = move
    return out


def background(params, seeds, shuffle=False):
    r = paths(tapes(params,seeds,shuffle=shuffle),params,1,0,0)
    return measure(r.reshape(-1,390))


def fit_intraday():
    target = FROZEN["targets"]
    keys = ["acf1","abs_acf1","abs_acf1_daily_scaled"]
    def params(x):
        return dict(Q2, client_factor=x[0], daily_log_sd=x[1], intraday_sd=x[2])
    def residual(x):
        values = background(params(x),TRAIN)
        return [values[k]-target[k] for k in keys]
    opt = least_squares(residual, [Q2["client_factor"],.27,.32],
                        bounds=([.1,.01,0.],[3.,.9,.8]), diff_step=1e-4, gtol=1e-9)
    if not opt.success:
        raise RuntimeError(opt.message)
    spec = params(opt.x)
    spec["minute_sigma"] *= target["mean_day_rv_pct"]/background(spec,TRAIN)["mean_day_rv_pct"]
    measured = background(spec,TRAIN)
    (HERE/"intraday_fit.json").write_text(json.dumps(dict(params=spec,train=measured,targets=target,
                                                      active_bounds=opt.active_mask.tolist()),indent=2)+"\n")
    return spec


if __name__ == "__main__":
    print(fit_intraday())
