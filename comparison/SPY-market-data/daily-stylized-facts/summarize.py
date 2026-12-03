# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Pooled daily moments, resampling independent simulation paths."""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def return_moments(x):
    return np.stack([(x ** power).mean(axis=1) for power in range(1, 5)], axis=1)


def pair_moments(x, y):
    return np.stack([v.mean(axis=1) for v in (x, y, x*x, y*y, x*y)], axis=1)


def kurtosis(moments):
    mean, second, third, fourth = moments.T
    fourth_central = fourth - 4*mean*third + 6*mean**2*second - 3*mean**4
    return fourth_central / (second - mean**2)**2


def correlation(moments):
    x, y, xx, yy, xy = moments.T
    return (xy - x*y) / np.sqrt((xx - x*x) * (yy - y*y))


def main():
    data = np.load(HERE / "daily.npz")
    n = len(data["seeds"])
    rng = np.random.default_rng(909)
    weights = rng.multinomial(n, np.full(n, 1/n), size=4000) / n

    def estimates(statistic, moments):
        return statistic(moments.mean(axis=0, keepdims=True))[0], statistic(weights @ moments)

    rows = []
    for gamma, path in zip(data["gamma"], data["paths"]):
        returns, rv, volume = path.transpose(2, 0, 1)
        assert np.isfinite(path).all()
        absolute = np.abs(returns)
        monthly = returns.reshape(n, -1, 21).sum(axis=2)
        observed, replicates = {}, {}

        def record(name, lag, statistic, moments):
            observed[name, lag], replicates[name, lag] = estimates(statistic, moments)

        record("kurtosis_daily", 0, kurtosis, return_moments(returns))
        record("kurtosis_21d", 0, kurtosis, return_moments(monthly))
        for results in (observed, replicates):
            results["kurtosis_daily_minus_21d", 0] = results["kurtosis_daily", 0] - results["kurtosis_21d", 0]
        for lag in range(1, 21):
            for name, series in (("r_acf", returns), ("abs_acf", absolute), ("volume_acf", volume)):
                record(name, lag, correlation, pair_moments(series[:, :-lag], series[:, lag:]))
        record("leverage", 1, correlation, pair_moments(returns[:, :-1], absolute[:, 1:]))
        record("volume_rv", 0, correlation, pair_moments(volume, rv))
        record("volume_abs", 0, correlation, pair_moments(volume, absolute))

        # The seminar centres the return before taking its absolute value.
        centred_absolute = np.abs(returns - returns.mean())
        for lag in (5, 20):
            record("seminar_abs_acf", lag, correlation,
                   pair_moments(centred_absolute[:, :-lag], centred_absolute[:, lag:]))

        # Simultaneous band across signed return lags 1–20 within this regime.
        errors = [replicates["r_acf", k] - observed["r_acf", k] for k in range(1, 21)]
        width = np.quantile(np.max(np.abs(errors), axis=0), 0.95)
        for key, estimate in observed.items():
            name, lag = key
            low, high = np.quantile(replicates[key], [0.025, 0.975])
            band = (estimate - width, estimate + width) if name == "r_acf" else ("", "")
            rows.append((gamma, name, lag, estimate, low, high, *band))

    with (HERE / "summary.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["gamma", "metric", "lag", "estimate", "low", "high", "all_lags_low", "all_lags_high"])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
