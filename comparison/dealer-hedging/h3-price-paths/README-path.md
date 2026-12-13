# What are the differences between fixed and active hedge prices

Each minute, two prices are compared after the same auction number. In the first scenarios, dealers update the hedge according to the schedule, in the second they hold the initial position until closing. Both markets are asked the same news and external bids; subsequent prices and participants’ decisions depend on their trajectories.

The basic value is 100 × |active-price − check price| / check price. For example, 0.02% means that the prices of the two regimes differed by two basis points on average from the control level. The value is calculated for each minute and then averaged by 390 minutes, three days and 256 scenarios. Nearby is the average difference with the sign: a positive value means that the active path was on average higher than the control path. A small average with a sign can hide deviations in both directions.

Volatility characterizes price changes over time, and this indicator measures the distance between two prices per minute. Its value is the same for all step and phase measurements of RV. The price in the denominator is characteristic of specific scenarios and minutes. Modes may already vary when opening the second day after the general starting day and the warm-up day.

## Results on a tested grid

For either of the two gammas and any timetable, the mean absolute divergence decreased sequentially as you progressed to each next verified depth. At each of the 40 depths, the discrepancy was arranged according to a schedule: the largest with a minute-by-minute update, then with an update every 3 and 5 minutes, the smallest with an update every 15 minutes. This is how the observed averages behave; the monotony test was not included in the statistical plan.

| Hedge interval | Gamma | 0,5× | 1× | 12× |
|---|---|---:|---:|---:|
| 1 minute | Positive | 0,011848% | 0,005159% | 0,000401% |
| 3 minutes | Positive | 0,008000% | 0,003822% | 0,000308% |
| 5 minutes | Positive | 0,006111% | 0,003016% | 0,000247% |
| 15 minutes | Positive | 0,003411% | 0,001741% | 0,000144% |
| 1 minute | Negative | 0,013107% | 0,005544% | 0,000405% |
| 3 minutes | Negative | 0,008002% | 0,003816% | 0,000308% |
| 5 minutes | Negative | 0,006125% | 0,003017% | 0,000247% |
| 15 minutes | Negative | 0,003404% | 0,001741% | 0,000144% |

At a depth of 1× and a hedge every 3 minutes for a positive gamma, the mean absolute deviation is 0.003822% (individual 95% CI from 0.003712% to 0.003934%). The average difference with the sign is +0.000021%. For negative gamma, the corresponding averages are equal 0.003816% and −0.000021%. For a price of about 100 monetary units, the distance of 0.003822% corresponds to approximately 0.0038 monetary units.

All 819,200 previously stored RV values, 81,920 paired rows with estimates of discrepancy and 320 lines of summary were checked. When recalculated on the same trajectories, all RV values coincided with the previous ones.

## Files and checks

- [Plan before calculation](PLAN-path.md).
- [Paired values](path_raw.csv) These include three separate daily averages and one three-day average for each indicator. Each line has exactly one seed, depth, schedule and gamma sign.
- [Summary](path_summary.csv) contains average and separate 95% percentile intervals of 20,000 resamples of whole seed. The columns mean_abs_pct and mean_signed_pct are expressed as percentages of the price. When comparing different schedules, their scores on one seed are dependent.
- [Script of the experiment](path_measure.py) It uses an engine previously used for [schedule comparison](../../hedge-frequency-and-rv/h3-schedule-grid-replication/README.md). For each path, it restores the previous RVs and requires a precise match to the original pairs.csv file. The engine controls the preservation of money and shares, the finiteness of returns and the observance of schedules. Separately, the matching of control prices for two signs, the positivity of prices and formulas on predetermined paths are checked.

Python 3.12 command with v5 dependencies from the root of the project

```sh
v5/.venv/bin/python comparison/dealer-hedging/h3-price-paths/path_measure.py --workers 3
```
