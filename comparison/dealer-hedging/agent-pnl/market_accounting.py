# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""
Intraday call-auction research simulator

Mathematical sources:
1) Black & Scholes (1973), doi:10.1086/260062; 
2) feedback mechanism compared with Buis et al. (2024), doi:10.1016/j.jedc.2024.104880.

The linear schedules and population parameters below are modelling choices, not estimates from those papers.
"""


from __future__ import annotations

from math import erfc, sqrt
import numpy as np
from scipy.special import ndtr, stdtrit

MINUTES = 390
DAYS = 4
AGENTS = {"fundamentalists": 40, "trend_followers": 20, "clients": 20, "dealers": 20} #number of agents
# Artificial shares (fractional trading); call multiplier folded into underlying units.
OPTION_UNITS = 650.
BASE_FLOW = 100.  # demand that shifts the clearing log-price one input minute sigma
# Base Flow = D = (Q * sigma_m) / (100 * (log(S[t]) - log(S[t-1]))) where Q is number of stocks
TRADING_YEAR = 252 * MINUTES
_NORMAL_CDF = np.vectorize(lambda x: 0.5 * erfc(-x / sqrt(2.)), otypes=[float]) 


def bs(spot, strike, tau, sigma, kind="call", rate=0.):
    """European cash-settled price, delta, gamma. tau in years, sigma annualized.

    At kink delta = 0.5, gamma is undefined and zero elsewhere. Never rebalance at expiry.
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
    """
    At move x, provider i offers to buy intercept_i - slope_i*x shares.
    Solve sum of all desired orders = 0; every participant trades at the same mark.
    """
    x = (intercept.sum(axis=1) + market_orders.sum(axis=1))/slopes.sum()
    return x, np.concatenate((intercept-x[:,None]*slopes,market_orders),axis=1)


def _volatility_inputs(volatility_model):
    """Human for Humans: Returns: 
    phi – yesterday’s influence, 
    sd – day-to-day variation, 
    df – extreme-news frequency, 
    amplitude – news strength
    
    AR(1) log-scale parameters, Student degrees of freedom, news amplitude."""
    defaults = {"daily_phi": 0., "daily_log_sd": 0., "news_df": None, "news_scale": 1.}
    if volatility_model is not None:
        if set(volatility_model) - defaults.keys():
            raise ValueError("unrecognized volatility_model parameter")
        defaults.update(volatility_model)
    phi, sd, df, amplitude = (defaults[k] for k in ("daily_phi", "daily_log_sd", "news_df", "news_scale"))
    if not np.isfinite(phi) or abs(phi) >= 1 or not np.isfinite(sd) or sd < 0:
        raise ValueError("require abs(daily_phi)<1 and daily_log_sd>=0")
    if not np.isfinite(amplitude) or amplitude <= 0:
        raise ValueError("news_scale must be positive and finite")
    if df is not None and (not np.isfinite(df) or df <= 2):
        raise ValueError("news_df must be None or finite and greater than 2 for unit variance")
    return phi, sd, df, amplitude # yesterday’s influence, day-to-day variation, extreme-news frequency, news strength


def _daily_scales(seeds, phi, sd):
    """Human for Humans: Return multiplier of the market activeness

    Return stationary daily lognormal multipliers, normalized to E[M^2]=1."""
    if sd == 0:
        return np.ones((len(seeds), DAYS))
    # A named child stream avoids shifting the public-news and client tapes of v3.
    z = np.stack([np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(4,)))
                  .standard_normal(DAYS) for seed in seeds])
    states = np.empty_like(z)
    states[:,0] = sd*z[:,0]
    innovation_sd = sd*np.sqrt(1-phi**2)
    for d in range(1,DAYS):
        states[:,d] = phi*states[:,d-1]+innovation_sd*z[:,d]
    return np.exp(states-sd**2)


def _news_quantiles(z, df):
    """Human for Humans: turns Z ditribution into t-Student
    
    Unit variance Student shocks with same ranks as the v3 normal tape."""
    if df is None:
        return z
    # Use the smaller tail probability to avoid losing precision in 1-CDF.
    magnitude = -stdtrit(df,ndtr(-np.abs(z)))*np.sqrt((df-2.)/df)
    return np.copysign(magnitude,z)


def simulate_batch(seeds, depth, gamma_sign, rebalance, minute_sigma, version=3, seasonality=None, volatility_model=None,
                   *, news_pass=0., trend_factor=1., client_factor=1., audit=False, hedge_every=1):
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

    client_block_cash = np.zeros((n,20))
    client_block_holdings = np.zeros((n,20))

    def block(share_change, price, contract_cash):
        # Client/dealer pairs exchange options and stock directly at opening/closing
        # marks. Boundary liquidity is assumed; these transfers never set a return.
        net_cash = contract_cash-share_change*price[:,None]
        client_block_cash[:] -= net_cash
        client_block_holdings[:] -= share_change
        holdings[:,dealers] += share_change
        holdings[:,clients] -= share_change
        cash[:,dealers] += net_cash
        cash[:,clients] -= net_cash

    agent_pnl = np.empty((n, DAYS-1, 100))
    client_noise_pnl = np.empty((n, DAYS-1, 20))
    noise_holdings = np.zeros((n,20))
    for day in range(DAYS):
        day_scale = daily_scales[:,day]
        opening_cash = cash[:,dealers].sum(axis=1)
        strike = np.exp(log_s)
        opening_wealth = cash + holdings*strike[:,None]
        block_open = client_block_cash + client_block_holdings*strike[:,None]
        previous_price = strike
        stock_gain = np.zeros_like(holdings)
        noise_gain = np.zeros_like(noise_holdings)
        log_k = log_s.copy()
        premium, delta, _ = bs(strike,strike,MINUTES/TRADING_YEAR,np.sqrt(variance)*annual_scale)
        block(-delta[:,None]*units, strike, -premium[:,None]*units)
        for m in range(MINUTES):
            z = innovations[day*MINUTES+m]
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
                delta = _NORMAL_CDF((log_s-log_k)/w+.5*w)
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
            log_s += move
            price = np.exp(log_s)
            price_change = (price-previous_price)[:,None]
            stock_gain += holdings*price_change
            noise_gain += noise_holdings*price_change
            noise_holdings += client_orders
            previous_price = price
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
            pnl = cash + holdings*price[:,None] - opening_wealth
            contract_gain = (payoff-premium)[:,None]*units
            stock_gain[:,dealers] += contract_gain
            stock_gain[:,clients] -= contract_gain
            np.testing.assert_allclose(pnl, stock_gain, atol=2e-7, rtol=0)
            block_gain = client_block_cash + client_block_holdings*price[:,None] - block_open
            np.testing.assert_allclose(pnl[:,clients], noise_gain+block_gain, atol=2e-7, rtol=0)
            np.testing.assert_allclose(pnl.sum(axis=1), 0, atol=2e-6, rtol=0)
            agent_pnl[:,day-1] = pnl
            client_noise_pnl[:,day-1] = noise_gain
            option_pnl[:,day-1] = units.sum()*(payoff-premium)
            dealer_pnl[:,day-1] = cash[:,dealers].sum(axis=1)-opening_cash
        cash_error = np.maximum(cash_error,np.abs(cash.sum(axis=1)-100_000_000))
        shares_error = np.maximum(shares_error,np.abs(holdings.sum(axis=1)))
    return dict(metrics,agent_pnl=agent_pnl,client_noise_pnl=client_noise_pnl,cash_error=cash_error,shares_error=shares_error,
                option_pnl=option_pnl,dealer_pnl=dealer_pnl,daily_scale=daily_scales[:,1:])

