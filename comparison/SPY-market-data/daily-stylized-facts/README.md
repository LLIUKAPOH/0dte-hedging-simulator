# Daily returns in v5 and the stylized facts from Lecture 11

At depth 1×, all three regimes produce daily returns with kurtosis above 3 and weak linear autocorrelation. Absolute returns cluster on adjacent days, but their autocorrelation fades by day five. The simulations show no consistent leverage effect.

| Indicator | No options | Negative gamma | Positive gamma |
|---|---:|---:|---:|
| Daily kurtosis (Gaussian benchmark 3) | 4.461 | 4.443 | 4.429 |
| Lag-one return autocorrelation | −0.007 | −0.009 | −0.009 |
| Absolute-return autocorrelation, lag 1 | 0.071 | 0.070 | 0.067 |
| Absolute-return autocorrelation, lag 5 | 0.002 | 0.003 | 0.002 |
| Absolute-return autocorrelation, lag 20 | −0.007 | −0.006 | −0.009 |
| Correlation of today’s return and tomorrow’s absolute return | −0.006 | −0.006 | −0.006 |
| Lag-one volume autocorrelation | 0.591 | 0.573 | 0.567 |
| Correlation of daily volume and daily RV | 0.978 | 0.970 | 0.966 |
| Kurtosis of 21-session returns | 3.020 | 3.016 | 3.021 |

## Measurement

The [simulation](run.py) uses the frozen v5 calibration. Each path spans 253 sessions including one warm-up session. For the first seed in each batch we check the next three days of minute returns and volumes against a standard short run. All regimes share shocks within each of 64 independent seeds, 87000000–87000063. Dealers rebalance every minute in both option regimes.

Daily log returns sum 390 minute returns and exclude overnight moves. Daily RV is the square root of the sum of squared minute returns. Volume counts shares traded at auction, excluding direct transfers at the session boundaries. Each seed provides 12 nonoverlapping 21-day periods. Correlations use pairs from the same path. News and client orders share a daily scale factor that mechanically links volume to volatility.

The [analysis](summarize.py) pools paths within each regime. In the [summary](summary.csv), `low` and `high` give pointwise 95% percentile intervals from 4,000 bootstrap draws of whole paths. For return autocorrelations, `all_lags_low` and `all_lags_high` give a simultaneous 95% band for lags 1–20 within each regime. Each draw uses the same paths for daily and 21-day kurtosis. Following the seminar notebook, `seminar_abs_acf` centers returns before taking absolute values.

## Reproduction

Run these commands from the project root with the v5 environment active.

```sh
python comparison/SPY-market-data/daily-stylized-facts/run.py
python comparison/SPY-market-data/daily-stylized-facts/summarize.py
```

With the [saved daily data](daily.npz), run only the second command. The `paths` array is indexed by regime, seed, day and statistic. See `gamma`, `seeds` and `fields` for the ordering.
