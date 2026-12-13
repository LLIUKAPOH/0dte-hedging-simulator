# OpenAI Codex (https://openai.com/codex/).
"""Price-relevant v5 state for replay and price-discovery checks. Prepared with OpenAI Codex.

The aggregate clearing equation is the one used in four-market-checks/01-depth.
Cash and other agents' inventories do not enter subsequent orders in this v5.
"""
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from scipy.special import ndtr
from scipy.stats import t as student

COMP = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(COMP / "hedge-frequency-and-rv/h3-current-auction-stress"),
                str(COMP / "hedge-frequency-and-rv/h3-clock-checks"),
                str(COMP.parent / "v5")]
from engine import _tapes
from phase_replication import mean_session_rv
from market import MINUTES, DAYS, BASE_FLOW, OPTION_UNITS, _daily_scales, simulate_batch
from market_frequency import simulate_batch as frequency_batch
from settings import fitted

FIT, MODEL, PASS = fitted()
SIGMA = FIT["minute_sigma"]
REACTION = np.average(np.linspace(.55, .95, 40), weights=np.linspace(.7, 1.3, 40))
NEW_REACTION = REACTION + (1-REACTION)*PASS
ALPHA = 2/(1 + np.linspace(3, 30, 20))
SEEDS = tuple(range(97_361_000, 97_361_256))
FORK = 270


@dataclass
class State:
    gap: np.ndarray              # log(F/S) at immediately preceding mark
    moneyness: np.ndarray        # log(S/K)
    variance: np.ndarray
    trend: np.ndarray            # normalized by baseline minute sigma
    stock: np.ndarray            # total dealer shares held

    def copy(self):
        return State(*(x.copy() for x in vars(self).values()))


def step(state, minute, news, clients, depth, signed_units, interval, replay=None):
    if replay is not None:
        order = replay
    elif interval and minute % interval == 0:
        w = np.sqrt(state.variance*(MINUTES-minute))
        delta = ndtr(state.moneyness/w + .5*w)
        order = -signed_units*delta-state.stock
    else:
        order = np.zeros_like(state.gap)
    move = (REACTION*state.gap + NEW_REACTION*news +
            SIGMA/(BASE_FLOW*depth)*(np.tanh(state.trend).sum(axis=1) + clients + order))
    state.gap += news-move
    state.moneyness += move
    state.trend += ALPHA*(move[:, None]/SIGMA-state.trend)
    state.variance = np.maximum(.97*state.variance + .03*move**2, (.05*SIGMA)**2)
    state.stock += order
    return move, order


def simulate(data, depth, sign, interval, replay=None):
    news, clients = data
    n = len(news)
    state = State(np.zeros(n), np.zeros(n), np.full(n, SIGMA**2),
                  np.zeros((n, 20)), np.zeros(n))
    moves, flows, gaps = (np.empty_like(news) for _ in range(3))
    snapshot = None
    for day in range(DAYS):
        state.moneyness.fill(0)
        state.stock = -sign*OPTION_UNITS*ndtr(.5*np.sqrt(MINUTES*state.variance))
        for m in range(MINUTES):
            if day == DAYS-1 and m == FORK:
                snapshot = state.copy()
            moves[:, day, m], flows[:, day, m] = step(
                state, m, news[:, day, m], clients[:, day, m], depth, sign*OPTION_UNITS,
                interval, None if replay is None else replay[:, day, m])
            gaps[:, day, m] = state.gap
    return moves, flows, gaps, snapshot


def rv(moves, k):
    return np.mean([mean_session_rv(moves[:, 1:], k, phase, "full")
                    for phase in range(k)], axis=0)


def interval_row(x):
    x = np.asarray(x)
    mean = float(x.mean())
    radius = float(student.ppf(.975, len(x)-1)*x.std(ddof=1)/np.sqrt(len(x)))
    return dict(n=len(x), mean=mean, ci95_low=mean-radius, ci95_high=mean+radius,
                median=float(np.median(x)), below=int((x<0).sum()),
                above=int((x>0).sum()), ties=int((x==0).sum()))


def baseline_audit(seeds, data, depth, sign, frequency, result):
    """Compare with explicit agent-by-agent clearing; reconstruct post-auction log gap."""
    args = dict(depth=depth, gamma_sign=sign, rebalance=bool(frequency),
                minute_sigma=SIGMA, seasonality=FIT["seasonality"], volatility_model=MODEL,
                news_pass=PASS, audit=True)
    if frequency in (0, 1):
        ref = simulate_batch(seeds, **args)
    else:
        ref = frequency_batch(seeds, hedge_every=frequency, **args)
    moves, flows, gaps = (x[:len(seeds), 1:] for x in result[:3])
    expected_gap = ref["old_gap"]/REACTION + data[0][:len(seeds), 1:]-ref["returns"]
    errors = dict(move=float(np.max(np.abs(moves-ref["returns"]))),
                  hedge_shares=float(np.max(np.abs(flows-ref["hedge_flow"]))),
                  post_log_gap=float(np.max(np.abs(gaps-expected_gap))))
    if errors["move"] > 1e-11 or errors["post_log_gap"] > 1e-11 or errors["hedge_shares"] > 1e-6:
        raise ArithmeticError(errors)
    return errors


def pulse_sizes(seeds):
    scales = _daily_scales(seeds, MODEL["daily_phi"], MODEL["daily_log_sd"])
    profile = np.asarray(FIT["seasonality"])
    return MODEL["news_scale"]*SIGMA*profile[FORK//30]/np.sqrt(np.mean(profile**2))*scales[:, -1]
