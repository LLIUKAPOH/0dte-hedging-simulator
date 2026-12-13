# Price differences between rebalanced and fixed hedges

We compare prices immediately after each matching auction. Dealers rebalance on schedule in one market and hold their opening hedge until the close in the other. Both markets receive the same news and external orders. Subsequent decisions and prices depend on each market’s own history.

The absolute percentage difference is 100 × |rebalanced price − fixed price| / fixed price. A value of 0.02% means an average distance of two basis points relative to the control. We average minute observations over 390 minutes, three days and 256 scenarios. The signed difference is positive when the rebalanced market has the higher price on average. Deviations in opposite directions can offset one another in the signed mean.

Volatility measures price changes over time. Divergence measures the distance between simultaneous prices and is invariant to RV sampling intervals and offsets. Each denominator uses that scenario’s control price in the same minute. Even when markets start together, later opening prices can differ.

## Results across the tested grid

For both gamma signs and every schedule, mean absolute divergence fell at each successive tested depth. At all 40 depths it was largest with minute hedging, followed by hedging every 3, 5 and 15 minutes, in that order. This ranking is descriptive. The plan included no formal monotonicity test.

| Hedge interval | Gamma | 0.5× | 1× | 12× |
|---|---|---:|---:|---:|
| 1 minute | Positive | 0.011848% | 0.005159% | 0.000401% |
| 3 minutes | Positive | 0.008000% | 0.003822% | 0.000308% |
| 5 minutes | Positive | 0.006111% | 0.003016% | 0.000247% |
| 15 minutes | Positive | 0.003411% | 0.001741% | 0.000144% |
| 1 minute | Negative | 0.013107% | 0.005544% | 0.000405% |
| 3 minutes | Negative | 0.008002% | 0.003816% | 0.000308% |
| 5 minutes | Negative | 0.006125% | 0.003017% | 0.000247% |
| 15 minutes | Negative | 0.003404% | 0.001741% | 0.000144% |

At depth 1× with three-minute hedging and positive gamma, mean absolute divergence was 0.003822% (pointwise 95% CI 0.003712% to 0.003934%). Mean signed divergence was +0.000021%. Under negative gamma the corresponding means were 0.003816% and −0.000021%. At a price of 100, a gap of 0.003822% represents about 0.0038 currency units.

We checked 819,200 archived RV values, 81,920 paired observations and 320 summary rows. Recalculating RV on the same paths reproduced every archived value exactly.

## Files and checks

- [Study plan](PLAN-path.md).
- [Paired values](path_raw.csv) give three daily means and one three-day mean per metric. Each row identifies one seed, depth, schedule and gamma sign.
- The [summary](path_summary.csv) reports means and pointwise 95% percentile intervals from 20,000 bootstrap draws of whole seeds. Both `mean_abs_pct` and `mean_signed_pct` are percentages of price. Schedules sharing a seed are dependent.
- The [script](path_measure.py) uses the [schedule comparison engine](../../hedge-frequency-and-rv/h3-schedule-grid-replication/README.md). Each path must reproduce the RV values in the original `pairs.csv` exactly. We check cash and share conservation, finite returns, adherence to schedules, identical control prices across signs, positive prices and the formulas on predefined paths.

Run this command from the project root with Python 3.12 and the v5 dependencies.

```sh
v5/.venv/bin/python comparison/dealer-hedging/h3-price-paths/path_measure.py --workers 3
```
