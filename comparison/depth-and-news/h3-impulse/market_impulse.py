# OpenAI Codex (https://openai.com/codex/).
"""Impulse intervention on the shared v5 auction. Prepared with OpenAI Codex.

simulate_batch is adapted from comparison/hedge-frequency-and-rv/h3-frequency/market_frequency.py.
The intervention starts before the final day's auction 270. With pulse_sign
set, histories always use ordinary delta before that auction.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "hedge-frequency-and-rv/h3-frequency"))
from market_frequency import (
    BASE_FLOW, DAYS, MINUTES, OPTION_UNITS, TRADING_YEAR, _NORMAL_CDF,
    _clearing_orders, _daily_scales, _news_quantiles, _volatility_inputs, bs,
)

FORK_MINUTE = 270


def simulate_batch(seeds, depth, gamma_sign, rebalance, minute_sigma, version=3, seasonality=None, volatility_model=None,
                   *, news_pass=0., trend_factor=1., client_factor=1., audit=False, hedge_every=1, filter_impact=False, pulse_sign=None):
    """Return per-run arrays; discard full burn-in day, retain 3 x 390 minutes.

    Input sigma = one-minute log-return scale, depth = slope multiplier. Numbered
    versions: underlying only, static initial hedge, optional dynamic rehedging.
    Here version selects the trading rules; volatility_model independently selects
    daily_phi, daily_log_sd, news_df (None = Gaussian), news_scale. Empty/None
    reproduces the v3 noise specification. The batch dimension has no economic
    interactions. Shorting/borrowing allowed.
    """
    # Independent ACF study: weights alter trading rules without changing random tapes.
    if (not np.all(np.isfinite([news_pass,trend_factor,client_factor]))
            or not 0 <= news_pass <= 1 or min(trend_factor,client_factor) < 0):
        raise ValueError("news_pass in [0,1] and nonnegative finite order factors required")
    if isinstance(hedge_every, bool) or not isinstance(hedge_every, int) or hedge_every < 1:
        raise ValueError("hedge_every must be a positive integer")
    if pulse_sign not in (None, -1, 0, 1):
        raise ValueError("pulse_sign must be None, -1, 0 or 1")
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
    phi, sd, df, amplitude = _volatility_inputs(volatility_model)
    daily_scales = _daily_scales(seeds, phi, sd)
    n = len(seeds)
    # Innovations depend on seed only. Every scenario consumes exactly this same tape.
    rngs = [np.random.default_rng(seed) for seed in seeds]
    innovations = np.stack([rng.standard_normal((DAYS*MINUTES,21)) for rng in rngs],axis=1)
    # Standardized t on news only; all client innovations remain conditional Gaussian.
    innovations[:,:,0] = _news_quantiles(innovations[:,:,0], df)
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
    total_slope = slopes.sum()
    avg_reaction = np.average(reactions,weights=slopes)
    avg_bias = np.average(private_bias,weights=slopes)
    if audit:
        for name in ("new_info","old_gap","trend","client","hedge"):
            metrics[name] = np.empty((n,DAYS-1,MINUTES))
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

    intervention = {}
    for day in range(DAYS):
        day_scale = daily_scales[:,day]
        opening_cash = cash[:,dealers].sum(axis=1)
        strike = np.exp(log_s)
        log_k = log_s.copy()
        premium, delta, _ = bs(strike,strike,MINUTES/TRADING_YEAR,np.sqrt(variance)*annual_scale)
        block(-delta[:,None]*units, strike, -premium[:,None]*units)
        previous_hedge_impact = np.zeros(n)
        for m in range(MINUTES):
            z = innovations[day*MINUTES+m]
            after_fork = pulse_sign is not None and day == DAYS-1 and m >= FORK_MINUTE
            if after_fork:
                if m == FORK_MINUTE:
                    # Exact common state *before* either the pulse or signal intervention.
                    intervention["fork_state"] = np.column_stack((
                        log_s, fundamental, log_k, variance, trends, holdings,
                        cash, previous_hedge_impact, day_scale,
                    ))
                    intervention["amplitude"] = amplitude*news_scale[m]*day_scale
                # The standardized innovation has conditional variance one. Give a
                # fixed signed unit realization at the fork and keep the new
                # fundamental level thereafter. Client innovations are always zero.
                z = np.zeros_like(z)
                if m == FORK_MINUTE:
                    z[:,0] = pulse_sign
            # Public value news and clients' independent liquidity demand.
            news = amplitude*news_scale[m]*day_scale*z[:,0]
            if audit:
                previous_gap = fundamental-log_s
            fundamental += news
            client_orders = (BASE_FLOW*.32/np.sqrt(20))*day_scale[:,None]*z[:,1:]
            trend_orders = (BASE_FLOW*.20/20)*np.tanh(trends/minute_sigma)
            if trend_factor != 1.:
                trend_orders *= trend_factor
            if client_factor != 1.:
                client_orders *= client_factor
            if version==3 and rebalance and gamma_sign and m % hedge_every == 0:
                # The hedge order sees only the previous auction price and lagged
                # EWMA volatility. Trading clock runs to zero at the closing auction.
                w = np.sqrt(variance*(MINUTES-m))
                signal = log_s - previous_hedge_impact if filter_impact and (pulse_sign is None or after_fork) else log_s
                delta = _NORMAL_CDF((signal-log_k)/w+.5*w)
                hedges = -delta[:,None]*units-holdings[:,dealers]
            else:
                hedges = np.zeros_like(holdings[:,dealers])
            intercept = slopes*((fundamental-log_s)[:,None]*reactions+private_bias)
            if news_pass:
                # At w=1, absorb the entire current public innovation. Only the
                # news coefficient changes; old mispricing is corrected at the v4 rate.
                intercept += slopes*(news_pass*(1-reactions))*news[:,None]
            move, orders = _clearing_orders(intercept,slopes,
                               np.concatenate((trend_orders,client_orders,hedges),axis=1))
            if filter_impact or pulse_sign is not None:
                previous_hedge_impact = hedges.sum(axis=1) / total_slope
            log_s += move
            price = np.exp(log_s)
            holdings += orders
            cash -= price[:,None]*orders
            trends += trend_alpha*(move[:,None]-trends)
            variance = np.maximum(.97*variance+.03*move**2, (.05*minute_sigma)**2)
            if day:
                slot = (slice(None),day-1,m)
                if audit:
                    # Exact contemporaneous contribution to clearing log return.
                    # The slope-weighted constant private bias is numerically zero.
                    metrics["new_info"][slot] = (avg_reaction+news_pass*(1-avg_reaction))*news
                    metrics["old_gap"][slot] = avg_reaction*previous_gap+avg_bias
                    metrics["trend"][slot] = trend_orders.sum(axis=1)/total_slope
                    metrics["client"][slot] = client_orders.sum(axis=1)/total_slope
                    metrics["hedge"][slot] = hedges.sum(axis=1)/total_slope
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
    return dict(metrics,**intervention,cash_error=cash_error,shares_error=shares_error,
                option_pnl=option_pnl,dealer_pnl=dealer_pnl,daily_scale=daily_scales[:,1:])

