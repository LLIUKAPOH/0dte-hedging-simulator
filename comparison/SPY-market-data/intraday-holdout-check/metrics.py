# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Within-session SPY diagnostics and percentile intervals from session-level sums."""
import numpy as np


def _bootstrap_weights(n, empirical):
    """Count resampled sessions (market) or independent three-day seeds (model)."""
    rng = np.random.default_rng(710296)
    draws = 2000
    if empirical:
        starts = rng.integers(n, size=(draws, (n + 4) // 5))
        choices = ((starts[..., None] + np.arange(5)) % n).reshape(draws, -1)[:, :n]
    else:
        choices = rng.integers(n, size=(draws, n))
    counts = np.bincount((choices + n * np.arange(draws)[:, None]).ravel(),
                         minlength=draws * n).reshape(draws, n)
    return np.vstack([np.ones(n), counts]) / n


def summarize(grid, empirical: bool):
    """Return {metric: (point, 2.5%, 97.5%)} for chronological days or independent seeds."""
    x = np.asarray(grid, dtype=float)
    valid_shape = x.ndim == 2 if empirical else x.ndim == 3 and x.shape[1] == 3
    if not valid_shape or x.shape[-1] != 390 or len(x) < 2 or not np.isfinite(x).all():
        raise ValueError("Expected complete finite 390-minute sessions in at least two sampling units")
    units = len(x)
    x = x.reshape(-1,390)
    daily_var = np.square(x).sum(axis=1)
    if np.any(daily_var == 0):
        raise ValueError("Zero-RV day prevents daily RMS normalization")
    rv = 100 * np.sqrt(daily_var)
    log_rv = np.log(rv)
    # Centering makes the variance difference numerically stable across resamples.
    log_rv -= log_rv.mean()
    scaled = np.abs(x) / np.sqrt(daily_var[:, None] / 390)
    phase_rvs = []
    for phase in range(5):
        starts = np.r_[0, np.arange(phase or 5, 390, 5)]
        moves = np.add.reduceat(x, starts, axis=1)
        phase_rvs.append(100 * np.sqrt(np.square(moves).sum(axis=1)))

    daily = {
        "mean_day_rv_pct": rv,
        "first30_var_pct": 100 * np.square(x[:, :30]).sum(axis=1) / daily_var,
        "last30_var_pct": 100 * np.square(x[:, -30:]).sum(axis=1) / daily_var,
        "tail_3rms_pct": 100 * (scaled > 3).mean(axis=1),
        "rv5_over_rv1": np.mean(phase_rvs, axis=0) / rv,
    }
    corr_series = {"acf1": (x, 1), "abs_acf1": (np.abs(x), 1)}
    for lag in (1, 5, 15, 30):
        corr_series[f"abs_acf{lag}_daily_scaled"] = scaled, lag
    # Full days give every within-day moment the same number of lagged pairs.
    # A weighted mean of daily pair moments thus reproduces the pooled correlation.
    columns = [*daily.values(), log_rv, log_rv**2]
    for values, lag in corr_series.values():
        a, b = values[:, :-lag], values[:, lag:]
        columns.extend(v.mean(axis=1) for v in (a, b, a*a, b*b, a*b))
    unit_moments = np.column_stack(columns).reshape(units, -1, len(columns)).mean(axis=1)
    summaries = _bootstrap_weights(units, empirical) @ unit_moments
    metrics = {name: summaries[:, i] for i, name in enumerate(daily)}
    j = len(daily)
    variance = summaries[:,j+1] - summaries[:,j]**2
    metrics["day_rv_log_sd"] = np.sqrt(np.maximum(variance, 0) * len(x) / (len(x)-1))
    for i,name in enumerate(corr_series):
        j = len(daily) + 2 + 5*i
        a, b, aa, bb, ab = summaries[:,j:j+5].T
        metrics[name] = (ab-a*b) / np.sqrt((aa-a*a)*(bb-b*b))
    return {name: (float(values[0]), *map(float, np.quantile(values[1:], [.025,.975])))
            for name,values in metrics.items()}
