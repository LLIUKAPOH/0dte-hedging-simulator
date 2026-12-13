# OpenAI Codex (https://openai.com/codex/).
"""Market price versus the model's public value, with matched single-news forks.
Prepared with OpenAI Codex. Run from any working directory.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "01-replay"))
from market_observation import (
    COMP, SEEDS, FIT, MODEL, PASS, SIGMA, FORK, NEW_REACTION,
    _tapes, OPTION_UNITS, baseline_audit, interval_row, pulse_sizes, rv, simulate, step,
)

HORIZONS = (1, 5, 15)


def pulse_paths(snapshot, sign, frequency, sizes):
    out = {}
    for pulse in (-1, 0, 1):
        for hedging in (False, True):
            state = snapshot.copy()
            gaps, returns = [], []
            for lag in range(max(HORIZONS)):
                news = pulse*sizes if lag == 0 else np.zeros_like(sizes)
                move, _ = step(state, FORK+lag, news, np.zeros_like(news),
                               1., sign*OPTION_UNITS, frequency if hedging else 0)
                gaps.append(state.gap.copy())
                returns.append(move)
            out[pulse, hedging] = np.stack(gaps, axis=1), np.stack(returns, axis=1)
    for h in (False, True):
        for pulse in (-1, 1):
            np.testing.assert_allclose(out[pulse, h][1][:, 0]-out[0, h][1][:, 0],
                                       pulse*NEW_REACTION*sizes, atol=1e-15, rtol=0)
    return out


def legacy_pulse_error(paths, pulse, sign, frequency):
    """Independent old simulator retains full agent inventories and accounts."""
    sys.path.insert(0, str(COMP/"depth-and-news/h3-impulse"))
    from market_impulse import simulate_batch
    seeds = SEEDS[:3]
    actual = simulate_batch(seeds, depth=1., gamma_sign=sign, rebalance=True,
                            minute_sigma=SIGMA, seasonality=FIT["seasonality"],
                            volatility_model=MODEL, news_pass=PASS, hedge_every=frequency,
                            pulse_sign=pulse, audit=True)
    target = actual["returns"][:, -1, FORK:FORK+max(HORIZONS)]
    values = paths[pulse, True][1][:len(seeds)]
    np.testing.assert_allclose(values, target, atol=1e-11, rtol=0)
    return float(np.max(np.abs(target-values)))


def run():
    data = _tapes(SEEDS)
    fixed = simulate(data, 1., 1, 0)
    sizes = pulse_sizes(SEEDS)
    audit = {"fixed": baseline_audit(SEEDS[:4], data, 1., 1, 0, fixed)}
    day_rows, pulse_rows, day_summaries, pulse_summaries = [], [], [], []
    fixed_metrics = dict(mae_bp=1e4*np.abs(fixed[2][:, 1:]).mean(axis=(1, 2)),
                         rv1_pp=rv(fixed[0], 1), rv5_pp=rv(fixed[0], 5))
    for sign in (-1, 1):
        for frequency in (1, 3):
            active = simulate(data, 1., sign, frequency)
            audit[f"gamma{sign}_h{frequency}"] = baseline_audit(
                SEEDS[:4], data, 1., sign, frequency, active)
            active_metrics = dict(mae_bp=1e4*np.abs(active[2][:, 1:]).mean(axis=(1, 2)),
                                  rv1_pp=rv(active[0], 1), rv5_pp=rv(active[0], 5))
            # Verify the price error independently from cumulative differences of the tapes.
            expected_gap = np.cumsum((data[0]-active[0]).reshape(len(SEEDS), -1), axis=1)
            np.testing.assert_allclose(active[2].reshape(expected_gap.shape),
                                       expected_gap, rtol=0, atol=1e-14)
            for metric, a in active_metrics.items():
                f = fixed_metrics[metric]
                delta = a-f
                keys = dict(gamma=sign, hedge=frequency, metric=metric)
                day_rows.append(pd.DataFrame(dict(seed=SEEDS, **keys, fixed=f, active=a)))
                row = dict(**keys, fixed_mean=f.mean(), active_mean=a.mean(), **interval_row(delta))
                if metric.startswith("rv"):
                    row.update(below_minus_001=(delta<-.01).sum(), above_plus_001=(delta>.01).sum())
                day_summaries.append(row)
                if (sign, frequency, metric) == (1, 3, "mae_bp"):
                    pd.DataFrame(dict(seed=SEEDS, value=delta)).to_csv(HERE/"primary_seed.csv", index=False)
            paths = pulse_paths(active[3], sign, frequency, sizes)
            for pulse in (-1, 0, 1):
                for horizon in HORIZONS:
                    keys = dict(gamma=sign, hedge=frequency, shock=pulse, horizon=horizon)
                    frozen, dyn = (paths[pulse, h][0][:, horizon-1] for h in (False, True))
                    # Also subtract the same regime's zero-shock gap to remove pre-fork drift.
                    frozen0, dyn0 = (paths[0, h][0][:, horizon-1] for h in (False, True))
                    row = dict(seed=SEEDS, **keys, news_bp=1e4*pulse*sizes,
                               frozen_log_price_minus_value_bp=-1e4*frozen,
                               dynamic_log_price_minus_value_bp=-1e4*dyn,
                               frozen_response_residual_bp=-1e4*(frozen-frozen0),
                               dynamic_response_residual_bp=-1e4*(dyn-dyn0))
                    pulse_rows.append(pd.DataFrame(row))
                    f, a = 1e4*np.abs(frozen), 1e4*np.abs(dyn)
                    pulse_summaries.append(dict(**keys, frozen_mae_bp=f.mean(), active_mae_bp=a.mean(),
                                                **interval_row(a-f)))
            audit[f"legacy_positive_pulse_gamma{sign}_h{frequency}"] = legacy_pulse_error(
                paths, 1, sign, frequency)
    pd.concat(day_rows).to_csv(HERE/"day_pairs.csv", index=False)
    pd.DataFrame(day_summaries).to_csv(HERE/"day_summary.csv", index=False)
    pd.concat(pulse_rows).to_csv(HERE/"impulse_pairs.csv.gz", index=False,
                                compression={"method":"gzip", "mtime":0})
    pd.DataFrame(pulse_summaries).to_csv(HERE/"impulse_summary.csv", index=False)
    audit.update(absolute_log_gap_reconstructed=True, first_move_pulse_slope_verified=True)
    (HERE/"audit.json").write_text(json.dumps(audit, indent=2)+"\n")


if __name__ == "__main__":
    run()
