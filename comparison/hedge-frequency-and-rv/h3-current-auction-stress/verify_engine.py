# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Check selected minute paths with individual orders and scalar Brent auction clearing."""
import inspect
import json
from pathlib import Path
from math import erfc, sqrt

import numpy as np
from scipy.optimize import brentq

from engine import batch, market, fitted

HERE = Path(__file__).resolve().parent
SEEDS = [48_000_007, 48_000_073, 48_000_155, 48_003_015, 48_003_132]
# Include concentrated flow, weak liquidity, large books and sparse rebalancing.
CASES = [
    ("base", {}, 1.0, 1, 650, 1.0),
    # At this depth seed 48000073 needs the bisection fallback near expiry.
    ("low_depth_solver", {}, 0.5, 1, 650, 1.0),
    ("size50", {"population": (20, 10, 10, 10)}, 1.0, 5, 650, 1.0),
    ("size200", {"population": (80, 40, 40, 40)}, 1.0, 15, 650, 1.0),
    ("mix10_50", {"population": (10, 50, 20, 20), "per_agent": True}, 1.0, 1, 650, 1.0),
    ("quarter_depth", {"population": (10, 50, 20, 20)}, 0.25, 3, 650, 1.0),
    ("wide_depth", {}, 12.0, 3, 650, 1.0),
    ("short_memory", {"memory": (5, 10)}, 1.0, 5, 650, 1.0),
    ("aggressive", {"trend_factor": 2., "reversion": 1.25}, 1.0, 1, 650, 1.0),
    ("large_position", {}, 1.0, 3, 1300, 1.0),
    ("client_double", {"client_factor": 2.}, 1.0, 1, 650, 1.0),
    ("news_half", {}, 1.0, 3, 650, 0.5),
    ("joint_large_position", {"trend_factor": 2., "reversion": 1.25}, 0.25, 15, 2600, 0.5),
    ("small_position", {"population": (80, 40, 40, 40)}, 2., 5, 325, 1.),
    ("joint_flow", {"population": (20, 10, 10, 10), "client_factor": 0.5}, 12., 15, 650, 2.),
    ("zero_position", {"client_factor": 2.}, 1., 5, 0., 1.),
]


def reference(config, depth, hedge, units, news_factor, mode):
    # Retain every participant, book transfer, draw and clearing step of the
    # archived population simulator. Replace only how it forms a dealer order.
    original = inspect.getsource(market.simulate_batch)
    first = original.index("            if version==3 and rebalance and gamma_sign:")
    last = original.index("            intercept = ", first)
    clearing = "            move, orders = _clearing_orders(intercept,slopes,"
    assert original.count(clearing) == 1

    def brent_orders(intercept, slopes, trend, clients, units_by_dealer, shares, moneyness, w):
        orders = []
        exposure = units_by_dealer.sum()
        slope = slopes.sum()
        for i in range(len(shares)):
            intercept_i = intercept[i].sum() + trend[i].sum() + clients[i].sum()
            upper = (intercept_i - shares[i].sum()) / slope

            def delta(move):
                return 0.5 * erfc(-((moneyness[i] + move) / w[i] + 0.5 * w[i]) / sqrt(2.0))

            def balance(move):
                return move - upper + exposure / slope * delta(move)

            move = brentq(balance, upper - exposure / slope - 1e-13, upper + 1e-13,
                          xtol=1e-18, rtol=1e-15)
            orders.append(-units_by_dealer * delta(move) - shares[i])
        return np.array(orders)

    variant = (original[:first] + original[last:]).replace(clearing, """            if m % interval == 0:
                hedges = brent_orders(intercept, slopes, trend_orders, client_orders, units,
                                      holdings[:, dealers], log_s-log_k, np.sqrt(variance*(MINUTES-m)))
            else:
                hedges = np.zeros_like(holdings[:, dealers])
""" + clearing)
    if mode in ("fixed", "lag"):
        variant = original.replace("if version==3 and rebalance and gamma_sign:",
                                   "if version==3 and rebalance and gamma_sign and m % interval == 0:")
    namespace = {**vars(market), "interval": hedge, "brent_orders": brent_orders, "OPTION_UNITS": units}
    exec(compile(variant, "<individual-agent reference with Brent solver>", "exec"), namespace)
    fit, model, response = fitted()
    model = dict(model, news_scale=model["news_scale"] * news_factor)
    return namespace["simulate_batch"](SEEDS, depth, 1, mode != "fixed", fit["minute_sigma"], **config,
                                       seasonality=fit["seasonality"], volatility_model=model, news_pass=response)


def main():
    checks = []
    for name, config, depth, hedge, units, news in CASES:
        for mode in ("fixed", "lag", "current"):
            result = reference(config, depth, hedge, units, news, mode)
            fast = batch(SEEDS, config, depth, hedge, units, mode, news_factor=news)
            np.testing.assert_allclose(result["returns"], fast, rtol=0, atol=2e-12)
            cash_error = float(result["cash_error"].max())
            shares_error = float(result["shares_error"].max())
            assert cash_error < 1e-4 and shares_error < 1e-6
            checks.append(dict(case=name, mode=mode, seeds=SEEDS, depth=depth, hedge=hedge,
                               units=units, news_factor=news, config=config, seed_count=len(SEEDS),
                               max_return_error=float(np.max(np.abs(result["returns"] - fast))),
                               max_cash_error=cash_error, max_shares_error=shares_error))
    (HERE / "engine_check.json").write_text(json.dumps(checks, indent=2) + "\n")


if __name__ == "__main__":
    main()
