# H3 in depth, hedge frequency and RV sampling interval

[Interactive tables and graphs](Depth%20and%20hedging.html) · [360 cells](summary.csv) · [Threshold points](cutoffs.csv) · [9 paired comparisons of the ends of the grid](endpoints.csv) · [RV on all trajectories](raw.csv) · [Plan](PLAN.md).

The linked English explorer covers the original studies. Its first two pages show positive gamma and its last two show negative gamma. The extended grid includes a three-minute interval and uses a [separate family of two-sided tests](../h3-signed-rv-depth/PLAN.md). The [three-tab explorer attached to the reports](../../../output/H3-depth.html) uses the replication data and includes a mixed dealer population.

This study uses 256 scenarios with positive dealer gamma. For each of 40 depths, we simulate one fixed hedge and three rebalancing schedules, giving 40,960 paths. We sample RV from the open at three intervals and average the three post-warm-up days within each scenario. The control uses the same depth, sampling interval and seed. A negative `mean_pp` indicates lower mean RV with rebalancing. The fields `wins` and `ties` count strict decreases and equal outcomes.

## Depths with a significant majority of RV decreases

| Hedge interval | RV every 1 min | RV every 5 min | RV every 15 min |
|---|---|---|---|
| 1 minute | 5.625×–12× | 0.75×–12× | 0.75×–12× |
| 5 minutes | None | 0.5×–12× | 3×–12× |
| 15 minutes | None | 0.5×–8× | 0.5× and 0.75× only |

Ranges include the tested endpoints and apply only to the observed depth grid after correction over 369 tests. At 12× with 15-minute hedging, RV fell in 154/256 pairs at five-minute sampling and 140/256 at 15-minute sampling. Neither majority was significant after correction.

The frequency of decreases and their mean size can move in opposite directions. With one-minute hedging and five-minute sampling, moving from 1× to 12× increased the count of decreases from 228 to 256, while the mean reduction fell from 0.01876 to 0.00272 pp.

The endpoint comparison subtracts each seed’s effect at 0.5× from its effect at 12×. All 256 differences were negative at one-minute sampling for every schedule. With one-minute hedging, 121 differences were negative at five-minute sampling and 127 at 15 minutes. Confidence intervals for means are individual. Reusing these scenarios does not provide an independent replication. Depth is a model multiplier with no direct conversion to SPY liquidity.

## Reproduction

From the root of the project with Python 3.12 and v5 dependencies:

~~~sh
python comparison/hedge-frequency-and-rv/h3-rv-depth/run.py --workers 4
python comparison/hedge-frequency-and-rv/h3-rv-depth/summarize.py
python comparison/hedge-frequency-and-rv/h3-rv-depth/view.py
~~~

The simulator checks the preservation of money and shares, the schedule of transactions and the completeness of the panel. All 40,960 values of minute RV are checked against the previous experience in depth, all 3,072 values at 1× - with the previous frequency and measurement matrix. Reconciliation requires precise numerical equality.
