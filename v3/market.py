# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Intraday call-auction research simulator. No network or global random state.

Original implementation generated with OpenAI Codex for this project. Mathematical
sources: Black & Scholes (1973), doi:10.1086/260062; feedback mechanism compared
with Buis et al. (2024), doi:10.1016/j.jedc.2024.104880. The linear schedules and
population parameters below are modelling choices, not estimates from those papers.
"""
from __future__ import annotations

from math import erfc, sqrt
import numpy as np

MINUTES = 390
DAYS = 4
AGENTS = {"fundamentalists": 40, "trend_followers": 20, "clients": 20, "dealers": 20}
# Artificial shares (fractional trading); call multiplier folded into underlying units.
OPTION_UNITS = 650.
BASE_FLOW = 100.  # demand that shifts the clearing log-price one input minute sigma
TRADING_YEAR = 252 * MINUTES
_NORMAL_CDF = np.vectorize(lambda x: 0.5 * erfc(-x / sqrt(2.)), otypes=[float])


def bs(spot, strike, tau, sigma, kind="call", rate=0.):
    """European cash-settled price, delta, gamma. tau in years, sigma annualized.

    At expiry delta uses the midpoint convention at the kink; gamma is undefined
    at the kink (nan) and zero elsewhere. Never rebalance at expiry.
    """
    if kind not in ("call", "put"):
        raise ValueError("kind must be call or put")
    s, k, t, v = np.broadcast_arrays(*map(np.asarray, (spot, strike, tau, sigma)))
    if np.any(~np.isfinite([s,k,t,v])) or np.any((s<=0)|(k<=0)|(t<0)|(v<=0)):
        raise ValueError("positive finite spot, strike, volatility and nonnegative tau required")
    w = v * np.sqrt(np.where(t > 0, t, 1.))
    d1 = (np.log(s/k)+(rate+.5*v*v)*t)/w
    disc = np.exp(-rate*t)
    cp = 1 if kind == "call" else -1
    price = cp*(s*_NORMAL_CDF(cp*d1)-k*disc*_NORMAL_CDF(cp*(d1-w)))
    delta = cp*_NORMAL_CDF(cp*d1)
    gamma = np.exp(-.5*d1*d1)/(np.sqrt(2*np.pi)*s*w)
    return (np.where(t>0, price, np.maximum(cp*(s-k),0.)),
            np.where(t>0,delta,cp*np.heaviside(cp*(s-k),.5)),
            np.where(t>0,gamma,np.where(s==k,np.nan,0.)))


def _clearing_orders(intercept, slopes, market_orders):
    """At move x, provider i offers to buy intercept_i - slope_i*x shares.
    Solve sum of all desired orders = 0; every participant trades at the same mark.
    """
    x = (intercept.sum(axis=1) + market_orders.sum(axis=1))/slopes.sum()
    return x, np.concatenate((intercept-x[:,None]*slopes,market_orders),axis=1)


def simulate_batch(seeds, depth, gamma_sign, rebalance, minute_sigma, version=3, seasonality=None):
    """Return per-run arrays; discard full burn-in day, retain 3 x 390 minutes.

    Input sigma = one-minute log-return scale, depth = slope multiplier. Numbered
    versions: underlying only, static initial hedge, optional dynamic rehedging.
    The batch dimension has no economic interactions. Shorting/borrowing allowed.
    """
    seeds = list(seeds)
    if (not seeds or version not in (1,2,3) or gamma_sign not in (-1,0,1)
            or not (np.isfinite(depth) and depth>0 and np.isfinite(minute_sigma) and minute_sigma>0)):
        raise ValueError("invalid simulation parameters")
    # A historical time-of-day profile rescales public news only. Normalize so
    # the whole-session shock variance stays fixed; hedge and control share it.
    if seasonality is None:
        profile = np.ones(13)
    else:
        profile = np.asarray(seasonality,dtype=float)
        if profile.shape != (13,) or not np.all(np.isfinite(profile) & (profile>0)):
            raise ValueError("seasonality needs 13 positive half-hour RMS values")
        profile = profile/np.sqrt(np.mean(profile**2))
    news_scale = np.repeat(minute_sigma*profile,30)
    n = len(seeds)
    # Innovations depend on seed only. Every scenario consumes exactly this same tape.
    rngs = [np.random.default_rng(seed) for seed in seeds]
    innovations = np.stack([rng.standard_normal((DAYS*MINUTES,21)) for rng in rngs],axis=1)
    log_s = np.full(n,np.log(100.))
    fundamental = log_s.copy()
    # Cash and shares per agent, no interest on credit and no inventory caps.
    cash = np.full((n,100),1_000_000.)
    holdings = np.zeros((n,100))
    cash_error = np.zeros(n)
    shares_error = np.zeros(n)
    annual_scale = np.sqrt(TRADING_YEAR)
    variance = np.full(n, minute_sigma**2)
    trends = np.zeros((n,20))
    trend_alpha = 2/(1+np.linspace(3,30,20))
    # Heterogeneous fundamentalists quote around privately biased estimates with
    # different news-reaction speeds. Each supplies a continuous downward schedule.
    slopes = (BASE_FLOW*depth/minute_sigma)*np.linspace(.7,1.3,40)/40
    reactions = np.linspace(.55,.95,40)
    private_bias = np.linspace(-.35,.35,40)*minute_sigma
    private_bias -= np.average(private_bias,weights=slopes)
    dealer_weights = np.linspace(.5,1.5,20)/20
    units = (0 if version==1 else gamma_sign)*OPTION_UNITS*dealer_weights
    metrics = {k:np.empty((n,DAYS-1,MINUTES)) for k in
               ("returns","prices","hedge_flow","log_moneyness","volume")}
    option_pnl = np.empty((n,DAYS-1))
    dealer_pnl = np.empty_like(option_pnl)
    clients, dealers = slice(60,80),slice(80,100)

    def block(share_change, price, contract_cash):
        # Client/dealer pairs exchange options and stock directly at opening/closing
        # marks. Boundary liquidity is assumed; these transfers never set a return.
        net_cash = contract_cash-share_change*price[:,None]
        holdings[:,dealers] += share_change
        holdings[:,clients] -= share_change
        cash[:,dealers] += net_cash
        cash[:,clients] -= net_cash

    for day in range(DAYS):
        opening_cash = cash[:,dealers].sum(axis=1)
        strike = np.exp(log_s)
        log_k = log_s.copy()
        premium, delta, _ = bs(strike,strike,MINUTES/TRADING_YEAR,np.sqrt(variance)*annual_scale)
        block(-delta[:,None]*units, strike, -premium[:,None]*units)
        for m in range(MINUTES):
            z = innovations[day*MINUTES+m]
            # Public value news and clients' independent liquidity demand.
            fundamental += news_scale[m]*z[:,0]
            client_orders = (BASE_FLOW*.32/np.sqrt(20))*z[:,1:]
            trend_orders = (BASE_FLOW*.20/20)*np.tanh(trends/minute_sigma)
            if version==3 and rebalance and gamma_sign:
                # The hedge order sees only the previous auction price and lagged
                # EWMA volatility. Trading clock runs to zero at the closing auction.
                w = np.sqrt(variance*(MINUTES-m))
                delta = _NORMAL_CDF((log_s-log_k)/w+.5*w)
                hedges = -delta[:,None]*units-holdings[:,dealers]
            else:
                hedges = np.zeros_like(holdings[:,dealers])
            intercept = slopes*((fundamental-log_s)[:,None]*reactions+private_bias)
            move, orders = _clearing_orders(intercept,slopes,
                               np.concatenate((trend_orders,client_orders,hedges),axis=1))
            log_s += move
            price = np.exp(log_s)
            holdings += orders
            cash -= price[:,None]*orders
            trends += trend_alpha*(move[:,None]-trends)
            variance = np.maximum(.97*variance+.03*move**2, (.05*minute_sigma)**2)
            if day:
                slot = (slice(None),day-1,m)
                metrics["returns"][slot] = move
                metrics["prices"][slot] = price
                metrics["hedge_flow"][slot] = hedges.sum(axis=1)
                metrics["log_moneyness"][slot] = log_s-log_k
                metrics["volume"][slot] = .5*np.abs(orders).sum(axis=1)
        payoff = np.maximum(price-strike,0.)
        block(-holdings[:,dealers].copy(), price, payoff[:,None]*units)
        if day:
            option_pnl[:,day-1] = units.sum()*(payoff-premium)
            dealer_pnl[:,day-1] = cash[:,dealers].sum(axis=1)-opening_cash
        cash_error = np.maximum(cash_error,np.abs(cash.sum(axis=1)-100_000_000))
        shares_error = np.maximum(shares_error,np.abs(holdings.sum(axis=1)))
    return dict(metrics,cash_error=cash_error,shares_error=shares_error,
                option_pnl=option_pnl,dealer_pnl=dealer_pnl)


def simulate(seed,depth,gamma_sign,rebalance,minute_sigma,version=3,seasonality=None):
    """Single replication; see simulate_batch for units and stages."""
    return {k:v[0] for k,v in simulate_batch([seed],depth,gamma_sign,rebalance,
                                              minute_sigma,version,seasonality).items()}
