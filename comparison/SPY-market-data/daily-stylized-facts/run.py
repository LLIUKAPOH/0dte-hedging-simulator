# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Daily diagnostics with the frozen v5 rules and a longer simulation horizon."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
import market
from settings import fitted

SEEDS = range(87_000_000, 87_000_064)
SIGNS = (0, -1, 1)
DAYS = 252
BATCH_SIZE = 16


def simulate(job):
    sign, start = job
    seeds = SEEDS[start:start + BATCH_SIZE]
    fit, volatility_model, news_response = fitted()
    args = dict(
        depth=1.0, gamma_sign=sign, rebalance=bool(sign),
        minute_sigma=fit["minute_sigma"], version=3 if sign else 1,
        seasonality=fit["seasonality"], volatility_model=volatility_model,
        news_pass=news_response,
    )
    market.DAYS = 4
    reference = market.simulate_batch(seeds[:1], **args)
    market.DAYS = DAYS + 1  # The engine discards the first session.
    output = market.simulate_batch(seeds, **args)
    for key in ("returns", "volume"):
        np.testing.assert_allclose(output[key][0, :3], reference[key][0], rtol=0, atol=1e-12)

    returns = output["returns"]
    daily = np.stack((
        returns.sum(axis=-1),
        np.sqrt((returns ** 2).sum(axis=-1)),
        output["volume"].sum(axis=-1),
    ), axis=-1)
    return sign, start, daily


if __name__ == "__main__":
    paths = np.empty((len(SIGNS), len(SEEDS), DAYS, 3))
    jobs = [(sign, i) for i in range(0, len(SEEDS), BATCH_SIZE) for sign in SIGNS]
    with ProcessPoolExecutor(3) as pool:
        for sign, start, daily in pool.map(simulate, jobs):
            paths[SIGNS.index(sign), start:start + len(daily)] = daily
    np.savez_compressed(
        HERE / "daily.npz", paths=paths, seeds=SEEDS, gamma=SIGNS,
        fields=["log_return", "rv", "volume"],
    )
