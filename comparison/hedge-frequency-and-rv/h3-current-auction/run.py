# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Paired sample for H3 with a previous-price or auction-price call delta."""
import csv
import hashlib
import inspect
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np
from scipy.special import ndtr

from auction_rule import solve_current_delta

HERE = Path(__file__).resolve().parent
V5 = HERE.parents[2] / "v5"
sys.path.insert(0, str(V5))
import market
from settings import fitted

sys.path.insert(0, str(HERE.parent / "h3-clock-checks"))
from phase_replication import mean_session_rv

SEEDS = tuple(range(89_000_000, 89_000_256))


def current_engine(checks):
    """Reuse the full v5 loop in a private namespace, replacing only dealer demand."""
    def clear_current(intercept, slopes, trend, client, units, inventory, log_s, log_k, w):
        other_flow = intercept.sum(axis=1) + trend.sum(axis=1) + client.sum(axis=1)
        predicted, delta = solve_current_delta(other_flow, slopes.sum(), units.sum(),
                                                inventory.sum(axis=1), log_s - log_k, w)
        hedge = -delta[:, None] * units - inventory
        move, orders = market._clearing_orders(
            intercept, slopes, np.concatenate((trend, client, hedge), axis=1)
        )
        actual_delta = ndtr(((log_s + move) - log_k) / w + 0.5*w)
        residual = inventory + hedge + actual_delta[:, None]*units
        checks["max_move_error"] = max(checks["max_move_error"], float(np.abs(move - predicted).max()))
        checks["max_hedge_error_shares"] = max(checks["max_hedge_error_shares"], float(np.abs(residual).max()))
        checks["current_auctions"] += len(move)
        return move, orders, hedge

    original = inspect.getsource(market.simulate_batch)
    # Both replacements are checked literally. All random draws, the intercept,
    # clock, volatility, accounting and boundary blocks stay in the v5 function.
    previous_demand = """            if version==3 and rebalance and gamma_sign:
                # The hedge order sees only the previous auction price and lagged
                # EWMA volatility. Trading clock runs to zero at the closing auction.
                w = np.sqrt(variance*(MINUTES-m))
                delta = _NORMAL_CDF((log_s-log_k)/w+.5*w)
                hedges = -delta[:,None]*units-holdings[:,dealers]
            else:
                hedges = np.zeros_like(holdings[:,dealers])
"""
    standard_clear = """            move, orders = _clearing_orders(intercept,slopes,
                               np.concatenate((trend_orders,client_orders,hedges),axis=1))"""
    current_clear = """            w = np.sqrt(variance*(MINUTES-m))
            move, orders, hedges = clear_current(
                intercept, slopes, trend_orders, client_orders, units,
                holdings[:, dealers], log_s, log_k, w,
            )"""
    if original.count(previous_demand) != 1 or original.count(standard_clear) != 1:
        raise RuntimeError("The frozen v5 auction no longer matches the study adapter")
    source = original.replace(previous_demand, "").replace(standard_clear, current_clear)
    namespace = dict(vars(market), clear_current=clear_current)
    exec(compile(source, "<v5 current-price H3>", "exec"), namespace)
    return namespace["simulate_batch"]


def measures(returns, step):
    phases = [mean_session_rv(returns, step, offset, "full") for offset in range(step)]
    return {"open": phases[0], "phase_mean": np.mean(phases, axis=0)}


def main():
    fit, volatility, response = fitted()
    common = dict(depth=1., gamma_sign=1, minute_sigma=fit["minute_sigma"],
                  seasonality=fit["seasonality"], volatility_model=volatility,
                  news_pass=response, audit=True)
    checks = dict(current_auctions=0, max_move_error=0., max_hedge_error_shares=0.,
                  max_cash_error=0., max_shares_error=0.)
    current = current_engine(checks)
    rows = []
    for start in range(0, len(SEEDS), 64):
        seeds = SEEDS[start:start+64]
        paths = {
            "fixed": market.simulate_batch(seeds, version=2, rebalance=False, **common),
            "lag": market.simulate_batch(seeds, version=3, rebalance=True, **common),
            "current": current(seeds, version=3, rebalance=True, **common),
        }
        for path in paths.values():
            if np.shape(path["returns"]) != (len(seeds), 3, 390) or not np.isfinite(path["returns"]).all():
                raise ValueError("Incomplete or nonfinite path")
            for field in ("daily_scale", "new_info", "client"):
                np.testing.assert_array_equal(paths["fixed"][field], path[field])
            for field in ("cash_error", "shares_error"):
                checks["max_" + field] = max(checks["max_" + field], float(np.max(path[field])))
        for step in (1, 5):
            values = {name: measures(path["returns"], step) for name, path in paths.items()}
            for clock in ("open", "phase_mean"):
                for seed, fixed, lag, contemporaneous in zip(
                    seeds, values["fixed"][clock], values["lag"][clock], values["current"][clock], strict=True
                ):
                    rows.append((seed, step, clock, fixed, lag, contemporaneous))

    if checks["current_auctions"] != len(SEEDS)*4*390:
        raise ValueError("Missing solved auctions")
    for name, threshold in (("max_move_error", 1e-13), ("max_hedge_error_shares", 1e-9),
                            ("max_cash_error", 1e-5), ("max_shares_error", 1e-7)):
        if not np.isfinite(checks[name]) or checks[name] > threshold:
            raise ValueError(f"Failed {name}: {checks[name]}")
    checks["matched_exactly"] = ["daily_scale", "new_info", "client"]
    checks["v5_market_sha256"] = hashlib.sha256(Path(market.__file__).read_bytes()).hexdigest()
    with NamedTemporaryFile(mode="w", dir=HERE, newline="", delete=False) as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["seed", "rv_minutes", "clock", "fixed", "lag", "current"])
        writer.writerows(rows)
    Path(file.name).replace(HERE / "pairs.csv")
    (HERE / "audit.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
