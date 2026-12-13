# Hedging under positive and negative dealer gamma

In v5, dealers use Black–Scholes delta and either hold calls (positive gamma) or write them (negative gamma). Each sign has its own fixed opening hedge. Changing the hedge interval (1, 3, 5 or 15 minutes) changes trade times and price paths. Changing the RV interval (also 1, 3, 5 or 15 minutes) changes the nonoverlapping returns measured on each path. Both grids start at the open. Depth scales the slope of liquidity providers’ demand. Position size, calibration and execution follow baseline v5.

The [interactive tables and charts](../h3-rv-depth/Depth%20and%20hedging.html) retain the selected depth across four pages. See [schedule sensitivity and independent replication](../h3-clock-checks/README.md).

## Files and results

- The [protocol](PLAN.md) sets the design and decision rule.
- The [summary](summary.csv) contains 2 gamma signs × 40 depths × 4 schedules × 4 sampling intervals = 1,280 cells.
- [Paired data](raw.csv) contain 81,920 rows keyed by gamma sign, depth, seed and RV interval. Each RV averages three sessions after one warm-up day. `rv_frozen` gives the fixed control and the other four columns give the rebalancing schedules.
- Each cell contains 256 pairs. `wins`, `losses` and `ties` count decreases, increases and exact ties relative to the fixed hedge. `fraction` equals wins divided by wins plus losses. `mean_pp` and `median_pp` summarize rebalanced minus fixed RV in pp. `prob_low` and `prob_high` bound the individual 95% interval for the share, and `ci_low` and `ci_high` bound the interval for the mean.
- A direction of `lower` or `higher` identifies a significant majority after Holm correction across 1,280 two-sided sign tests. Otherwise the result is `inconclusive`. The earlier grid used one-sided tests with a different correction family, so identical RV values can yield different significance thresholds.
- These comparisons use the same 256 scenarios. They establish neither direct differences between signs or schedules nor a continuous depth threshold.

## Results

With positive gamma, 393 of 640 cells showed a significant majority of decreases, 134 showed increases and 113 were inconclusive. For negative gamma the counts were 8, 546 and 86. These frequencies depend on the uneven depth grid. The eight significant reductions under negative gamma occurred at 0.5× with both intervals at three minutes (one cell) or at 0.5×–2× with five-minute hedging and 15-minute sampling (seven cells).

At 1× with three-minute hedging and five-minute sampling, RV fell in all 256 positive-gamma pairs (mean −0.02757 pp) and rose in all 256 negative-gamma pairs (+0.03776 pp). With five-minute hedging and 15-minute sampling the signs reversed and the effects were much smaller at +0.000156 and −0.000161 pp respectively. There were no exact ties in any cell.

## Reproduction

Run from the repository root using Python 3.12 and `v5/requirements.txt`.

```sh
python comparison/hedge-frequency-and-rv/h3-signed-rv-depth/run.py --workers 4
python comparison/hedge-frequency-and-rv/h3-signed-rv-depth/summarize.py
python comparison/hedge-frequency-and-rv/h3-signed-rv-depth/build_view.py
python -m unittest discover -s comparison/hedge-frequency-and-rv/h3-signed-rv-depth -p 'test_signed_depth.py'
```

The second command alone summarizes saved pairs. The driver uses the `h3-frequency` simulator, common seeds and the `h3-frequency-depth` grid. It first checks both gamma signs and both hedge rules against the original 64 v5 seeds at five depths. It verifies earlier positive-gamma cells against `h3-rv-depth` and checks that fixed paths match across signs. Further checks cover cash and share conservation, scheduled trades, keys, finite values, completeness and agreement with earlier pairs. An independent test recomputes all 1,280 classifications and the step-down Holm correction from CSV. Keep the original relative paths to the model and comparison directories.
