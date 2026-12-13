"""Annual paths at intraday frequencies and validation of clearing and accounting.

Prepared with OpenAI Codex (https://openai.com/codex/). See PLAN.md (addendum).
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from run import BATCH_SIZE, DAYS, HERE, YEAR_SEEDS, market, FIT, VOLATILITY, RESPONSE
from summarize import corr, kurtosis, save_csv, save_json, spy_year


def minute_facts(returns):
    if returns.shape != (DAYS, 390) or not np.isfinite(returns).all():
        raise ValueError("Expected one complete market year")
    left, right = returns[:, :-1].ravel(), returns[:, 1:].ravel()
    prices = np.column_stack((np.zeros(DAYS), np.cumsum(returns, axis=1)))
    rv1 = np.linalg.norm(returns, axis=1)
    phases = []
    for offset in range(5):
        grid = np.unique(np.r_[0, np.arange(offset, 390, 5), 390])
        sampled = np.diff(prices[:, grid], axis=1)
        np.testing.assert_allclose(sampled.sum(axis=1), returns.sum(axis=1), atol=1e-13, rtol=0)
        if offset == 0:
            np.testing.assert_allclose(sampled, returns.reshape(DAYS, 78, 5).sum(axis=2),
                                       atol=1e-13, rtol=0)
        phases.append(np.linalg.norm(sampled, axis=1))
    return dict(minute_k=kurtosis(returns),
                acf_r_1min=corr(left, right),
                acf_abs_1min=corr(np.abs(left), np.abs(right)),
                reversal_pct=100*np.mean(left*right < 0),
                over_3sd_pct=100*np.mean(np.abs(returns) > 3*returns.std(axis=1, keepdims=True)),
                rv1_pct=100*rv1.mean(), rv5_pct=100*np.mean(phases, axis=0).mean())


def batch(job):
    label, sign, start = job
    seeds = YEAR_SEEDS[start:start+BATCH_SIZE]
    before = market.DAYS
    try:
        market.DAYS = DAYS+1
        data = market.simulate_batch(
            seeds, 1.0, sign or -1, bool(sign), FIT["minute_sigma"], audit=True,
            seasonality=FIT["seasonality"], volatility_model=VOLATILITY, news_pass=RESPONSE)
    finally:
        market.DAYS = before
    r = data["returns"]
    if not sign:
        np.testing.assert_array_equal(data["hedge_flow"], np.zeros_like(r))
    else:
        assert np.any(data["hedge_flow"] != 0)
    audit = sum(data[k] for k in ("new_info", "old_gap", "trend", "client", "hedge"))
    np.testing.assert_allclose(r, audit, rtol=0, atol=1e-12)
    np.testing.assert_allclose(data["log_moneyness"], r.cumsum(axis=2), rtol=0, atol=1e-12)
    change = np.diff(np.log(data["prices"].reshape(len(seeds), -1)), axis=1)
    np.testing.assert_allclose(r.reshape(len(seeds), -1)[:, 1:], change, rtol=0, atol=1e-12)
    check = np.stack((r.sum(axis=-1), np.linalg.norm(r, axis=-1),
                      data["volume"].sum(axis=-1)), axis=-1)
    with np.load(HERE.parent / "daily-stylized-facts/daily.npz") as old:
        idx = [0, -1, 1].index(sign)
        np.testing.assert_array_equal(seeds, old["seeds"][start:start+len(seeds)])
        np.testing.assert_array_equal([0, -1, 1], old["gamma"])
        np.testing.assert_allclose(check, old["paths"][idx, start:start+len(seeds)], atol=1e-10, rtol=0)
    errors = {key: np.max(np.abs(data[key])) for key in ("shares_error", "cash_error")}
    errors.update(clearing_error=np.max(np.abs(r-audit)),
                  price_error=np.max(np.abs(change-r.reshape(len(seeds), -1)[:, 1:])))
    if errors["shares_error"] > 1e-6 or errors["cash_error"] > 1e-4:
        raise ArithmeticError("Accounting mismatch")
    rows = [dict(variant=label, seed=seed, **minute_facts(ret)) for seed, ret in zip(seeds, r)]
    return rows, errors


def main():
    assert len(YEAR_SEEDS) == 64 and sum(market.AGENTS.values()) == 100
    regimes = [("v5", 0), ("short", -1), ("long", 1)]
    jobs = [(name, sign, i) for name, sign in regimes for i in range(0, len(YEAR_SEEDS), BATCH_SIZE)]
    values, errors = [], []
    with ProcessPoolExecutor(max_workers=2) as pool:
        for idx, (batch_values, batch_errors) in enumerate(pool.map(batch, jobs)):
            values.extend(batch_values)
            errors.append(batch_errors)
            if (idx+1) * BATCH_SIZE % len(YEAR_SEEDS) == 0:
                print(f'Checked {len(YEAR_SEEDS)} annual markets: {batch_values[0]["variant"]}', flush=True)
    assert len(values) == 3*len(YEAR_SEEDS)
    save_csv("minute_by_seed.csv", values)
    _, _, _, _, observed = spy_year()
    summary = []
    for name, _ in regimes + [("SPY", None)]:
        records = ([minute_facts(observed)] if name == "SPY"
                   else [r for r in values if r["variant"] == name])
        for metric in list(values[0])[2:]:
            x = np.array([r[metric] for r in records])
            if not np.isfinite(x).all():
                raise ValueError("Unexpected non-finite minute statistic")
            summary.append(dict(variant=name, metric=metric, n=len(x),
                                mean=x.mean(), sd=x.std(ddof=1) if len(x)>1 else ""))
    save_csv("minute_summary.csv", summary)
    save_json("integrity.json", dict(
        paths=len(values), minutes_per_path=DAYS*390, burn_in=390,
        agents=market.AGENTS, archive="daily-stylized-facts/daily.npz", matched=True,
        max_absolute_error={k: float(max(r[k] for r in errors)) for k in errors[0]}))


if __name__ == "__main__":
    main()
