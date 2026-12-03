# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Price paths from the H3 population study with two possible hedge timing rules."""
import ctypes
from functools import cache, lru_cache
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
sys.path.insert(0, str(HERE.parents[1] / "hypothesis-checks/agent-population-behavior"))
import market_population as market
from settings import fitted


@cache
def _kernel():
    # Each process owns its temporary library until the end of the run.
    directory = TemporaryDirectory(prefix="h3-auction-")
    library = Path(directory.name) / "auction.so"
    cmd = ["c++", "-std=c++17", "-O3", "-ffp-contract=off", "-fPIC", "-shared",
           str(HERE / "auction_kernel.cpp"), "-o", str(library)]
    if sys.platform == "darwin":
        cmd += ["-framework", "Accelerate"]
    subprocess.run(cmd, check=True)
    fn = ctypes.CDLL(str(library)).simulate
    ptr = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
    fn.argtypes = [ctypes.c_int]*4 + [ctypes.c_double]*8 + [ptr]*4
    fn.restype = ctypes.c_int
    return fn, directory


@cache
def _fit():
    return fitted()


@lru_cache(maxsize=2)
def _tapes(seeds):
    """The normalized client shock sum is invariant to splitting/merging 10/20/40 clients."""
    fit, model, _ = _fit()
    phi, sd, df, amplitude = market._volatility_inputs(model)
    scales = market._daily_scales(seeds, phi, sd)
    profile = np.asarray(fit["seasonality"])
    minute_scale = np.repeat(fit["minute_sigma"] * profile / np.sqrt(np.mean(profile**2)), 30)
    shape = len(seeds), market.DAYS, market.MINUTES
    news = np.empty(shape)
    clients = np.empty(shape)
    for i, seed in enumerate(seeds):
        shocks = np.random.default_rng(seed).standard_normal((market.DAYS, market.MINUTES, 21))
        news[i] = amplitude * minute_scale * scales[i, :, None] * market._news_quantiles(shocks[:, :, 0], df)
        clients[i] = market.BASE_FLOW*.32/np.sqrt(20.) * scales[i, :, None] * shocks[:, :, 1:].sum(axis=2)
    return news, clients


def batch(seeds, config, depth, hedge, units, mode, news_factor=1.):
    """Return three retained sessions per seed, shape (n,3,390), in log-return units.

    For the two additional 10/50 compositions pass the same config and depth
    multiplier as composition.py. The market retains its nominal depth units.
    """
    seeds = tuple(map(int, seeds))
    mode_code = {"fixed": 0, "lag": 1, "current": 2}[mode]
    if not mode_code:
        hedge = 1
    if not seeds or hedge not in (1, 3, 5, 15):
        raise ValueError("Expected seeds and a study hedge interval")
    known = {"population", "per_agent", "reversion", "memory", "trend_factor", "client_factor"}
    if config.keys() - known:
        raise ValueError(f"Unknown population parameter: {config.keys() - known}")
    nf, nt, nc, nd = config.get("population", (40,20,20,20))
    if min(nf, nt) < 1 or nc != nd or nc not in (10,20,40):
        raise ValueError("Unsupported population")
    fit, _, response = _fit()
    sigma = fit["minute_sigma"]
    per_agent = config.get("per_agent", False)
    if not np.isfinite([depth, units, news_factor]).all() or depth <= 0 or min(units, news_factor) < 0:
        raise ValueError("Expected positive depth and finite nonnegative exposure/news multiplier")
    slopes = (market.BASE_FLOW*depth/sigma) * np.linspace(.7, 1.3, nf) / (40 if per_agent else nf)
    reaction = np.average(np.linspace(.55, .95, nf), weights=slopes)
    news_pass = reaction + (1.-reaction)*response
    old_gap_weight = reaction * config.get("reversion", 1.)
    trend_weight = (market.BASE_FLOW*.20 / (20 if per_agent else nt)) * config.get("trend_factor", 1.)
    alpha = 2. / (1. + np.linspace(*config.get("memory", (3., 30.)), nt))
    news, clients = _tapes(seeds)
    out = np.empty((len(seeds), market.DAYS - 1, market.MINUTES))
    fn, _directory = _kernel()
    status = fn(len(seeds), hedge, mode_code, nt, sigma, 1./slopes.sum(), old_gap_weight,
                news_pass, trend_weight, units, news_factor, config.get("client_factor", 1.),
                alpha, news, clients, out)
    if status:
        raise ArithmeticError(f"Auction kernel failed, status {status}")
    return out
