# OpenAI Codex (https://openai.com/codex/).
"""Ablate the previous auction's direct aggregate hedge impact in the delta signal. OpenAI Codex."""
import csv
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[3] / 'v5'))
from inference import realized_vols
from market_frequency import simulate_batch
from settings import fitted


def same_trajectory(left, right):
    if left.keys() != right.keys():
        raise AssertionError("unexpected output keys")
    for key in left:
        np.testing.assert_array_equal(left[key], right[key], err_msg=key)


def run():
    fit, model, news_pass = fitted()
    fixed = dict(depth=1., rebalance=True, minute_sigma=fit['minute_sigma'],
                 seasonality=fit['seasonality'], volatility_model=model, news_pass=news_pass)
    # No immediately preceding hedge trade is possible in these controls.
    for gamma, interval in [(0, 1), (1, 5), (1, 15)]:
        params = dict(fixed, gamma_sign=gamma, hedge_every=interval)
        expected = simulate_batch([901, 902], filter_impact=False, **params)
        same_trajectory(expected, simulate_batch([901, 902], filter_impact=True, **params))

    with NamedTemporaryFile('w', dir=HERE, delete=False, newline='') as dest:
        writer = csv.writer(dest)
        writer.writerow(['seed', 'rv_filtered_1', 'rv_filtered_5', 'rv_filtered_15'])
        for first in range(45000000, 45000256, 64):
            seeds = list(range(first, first + 64))
            columns = []
            for interval in (1, 5, 15):
                data = simulate_batch(seeds, gamma_sign=1, hedge_every=interval, filter_impact=True, **fixed)
                if not np.all(np.isfinite(data['returns'])):
                    raise RuntimeError("non-finite return")
                if data['cash_error'].max() > 1e-4 or data['shares_error'].max() > 1e-6:
                    raise RuntimeError("accounts do not balance")
                columns.append(realized_vols(data['returns'])['day'])
            writer.writerows(zip(seeds, *columns, strict=True))
    Path(dest.name).replace(HERE / 'raw.csv')


if __name__ == '__main__':
    run()
