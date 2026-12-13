# OpenAI Codex (https://openai.com/codex/).
"""Positive gamma at fixed D=1, matched schedules. Implementation: OpenAI Codex."""
import csv
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np

HERE = Path(__file__).resolve().parent
V5 = HERE.parents[2] / "v5"
sys.path.insert(0, str(V5))

from inference import realized_vols
from market import simulate_batch as reference_batch
from market_frequency import MINUTES, simulate_batch
from settings import fitted

FIRST_SEED = 45_000_000
N = 256
SCHEDULES = (1, 5, 15)


def checked_batch(seeds, interval, params):
    rebalances = interval is not None
    result = simulate_batch(seeds, rebalance=rebalances, hedge_every=interval or 1, **params)
    if not np.isfinite(result["returns"]).all():
        raise ValueError("non-finite return")
    if np.max(result["cash_error"]) > 1e-4 or np.max(result["shares_error"]) > 1e-6:
        raise ValueError("account conservation failed")
    inactive = (np.arange(MINUTES) % interval != 0 if rebalances
                else np.ones(MINUTES, dtype=bool))
    if np.any(result["hedge_flow"][:, :, inactive] != 0):
        raise ValueError("unexpected trade outside the scheduled hedge auctions")
    return result


def run():
    fit, volatility_model, news_pass = fitted()
    params = dict(depth=1., gamma_sign=1, minute_sigma=fit["minute_sigma"],
                  seasonality=fit["seasonality"], volatility_model=volatility_model,
                  news_pass=news_pass)
    # Check every output, including price, returns, inventory transfers and P&L,
    # against the frozen reference before processing the study's new seeds.
    for interval in (None, 1):
        expected = reference_batch([117, 118], rebalance=interval is not None, **params)
        actual = checked_batch([117, 118], interval, params)
        for key in expected:
            np.testing.assert_array_equal(actual[key], expected[key])

    with NamedTemporaryFile(mode="w", newline="", dir=HERE, delete=False) as out:
        writer = csv.writer(out)
        writer.writerow(["seed", "rv_frozen", *(f"rv_{k}" for k in SCHEDULES)])
        for first in range(FIRST_SEED, FIRST_SEED + N, 64):
            seeds = list(range(first, first + 64))
            columns = []
            for interval in (None, *SCHEDULES):
                result = checked_batch(seeds, interval, params)
                columns.append(realized_vols(result["returns"])["day"])
            writer.writerows(zip(seeds, *columns, strict=True))
    Path(out.name).replace(HERE / "raw.csv")


if __name__ == "__main__":
    run()
