# Daytime properties of v5 yields by lecture 11

At a depth of 1× in all three modes, daily returns have increased cortosis and weak linear autocorrelation. Clustering of yields is noticeable in neighboring days and fades by the fifth day. There is no stable lever effect in these runs.

| Indicator | No options | Negative gamma | Positive gamma |
|---|---:|---:|---:|
| Daytime Kurtosis, Normal Landmark 3 | 4,461 | 4,443 | 4,429 |
| Correlation of Neighbouring Day Returns | −0,007 | −0,009 | −0,009 |
| Module correlation, lag 1 | 0,071 | 0,070 | 0,067 |
| Module correlation, lag 5 | 0,002 | 0,003 | 0,002 |
| Module correlation, lag 20 | −0,007 | −0,006 | −0,009 |
| Correlation of today’s yield and tomorrow’s module | −0,006 | −0,006 | −0,006 |
| Correlation of Neighboring Day Volumes | 0,591 | 0,573 | 0,567 |
| Correlation of daily volume and daily RV | 0,978 | 0,970 | 0,966 |
| Kurtosis of yields for 21 sessions | 3,020 | 3,016 | 3,021 |

## What exactly is counted?

[Script of a run](run.py) Calls the v5 engine with frozen calibration. In the working process, the path length has been increased to 253 sessions. The first serves as a warm-up. For the first seed of each package, minute returns and volumes for the next three days are checked with a regular short run. General external shocks set 64 independent seed, from 87000000 before 87000063. In both options modes, dealers update the hedge every minute.

The daily log yield consists of 390 minute returns. There's no night racing in the model. The daily RV is the root of the sum of their squares. The volume is equal to the sum of executed shares in minute auctions, without direct transfers of positions at the session boundary. Each seed has 12 non-overlapping periods of 21 days. A couple of days for correlations always belong to the same path. The total daily scale of news and customer flow creates a mechanical link between volume and volatility.

[Calculation of statistics](summarize.py) It brings together all aspects of each regime. In [table](summary.csv) `low` and `high` point-find 95%-e percentile intervals by 4000 Bootstrap repeats of whole paths. For autocorrelations of yield columns `all_lags_low` and `all_lags_high` They give a joint 95% lane of 1-20 lags within the regime. To compare day and 21-day cortosis, each replay uses the same pathways. In `seminar_abs_acf` The module is taken after the centering of returns, as in a seminar laptop.

## Reproduction

From the root of the project in Python environment v5

```sh
python comparison/SPY-market-data/daily-stylized-facts/run.py
python comparison/SPY-market-data/daily-stylized-facts/summarize.py
```

[Daytime data](daily.npz) Only the second command can be executed. Massive `paths` indexed by mode, seed, day and indicator. Their order is recorded in `gamma`, `seeds` and `fields`.
