# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""SPY/model comparison on the same intraday sampling grid. Code: OpenAI Codex, 2026-11-22."""
import numpy as np
from scipy.stats import kurtosis

def facts(returns, minute_sigma):
    """Rows are complete days. Never form a lagged pair across the close."""
    grid = np.asarray(returns, dtype=float).reshape(-1, 390)
    daily_rv = 100 * np.sqrt(np.square(grid).sum(axis=1))
    left, right = grid[:, :-1].ravel(), grid[:, 1:].ravel()
    def correlation(a, b):
        return float(np.corrcoef(a, b)[0, 1])
    def window_rv(start, end):
        return float(np.mean(100*np.sqrt(np.square(grid[:,start:end]).sum(axis=1))))
    return {
        "days": len(grid),
        "mean_day_rv_pct": float(daily_rv.mean()),
        "excess_kurtosis": float(kurtosis(grid.ravel(), fisher=True, bias=False)),
        "acf1": correlation(left, right),
        "abs_acf1": correlation(abs(left), abs(right)),
        "fraction_above_3_train_sigma": float(np.mean(abs(grid)>3*minute_sigma)),
        "first_hour_rv_pct": window_rv(0,60),
        "previous_hour_rv_pct": window_rv(270,330),
        "last_hour_rv_pct": window_rv(330,390)
    }
