# Where did the H3 threshold shift come from?

At 14 previous depths and 64 paired seed, 7,168 runs were performed: four combinations of parameters × two hedging methods for each level and seed. Positive gamma, contracts, initial hedge and rebalancing rules are the same. Depth in units D = 1 of the basic auction. Boundary variants reproduced the paired results v4 and v5 throughout the grid; intermediate at D=1 are checked with the previous decomposition. Parameters are read from frozen releases.

| Option | First majority | First significant H3 level | Stabilizations 1.75× | Primary 6× |
|---|---:|---:|---:|---:|
| v4 | 1,5× (34/64) | 1,75× | 45 | 64 |
| Just speeding up the reaction | 4× (38/64) | 6× | 16 | 45 |
| Just a reduction in amplitude | 1,75× (38/64) | 2× | 38 | 64 |
| v5 | 4× (36/64) | 6× | 11 | 45 |

Statistical criterion is a one-way accurate binomial test according to the sign of the pair difference "dynamic minus fixed hedge", Holm on 56 tests, α = 0.05. At 45/64 on the marked thresholds p after correction ≈0.028, at 46/64 for the variant with only a reduced amplitude at 2×p≈0.012. Expansion of the family from 28 to 56 tests changed the adjusted p, but the first supported levels of v4 and v5 remained. In all four cases, H3 has also undergone correction at subsequent depths. The grid ends at 12×. The threshold in a continuous scale can be between the points studied.

## Coupled classification changes

After reviewing the results, an additional check was made to see if the news parameter changed the probability of strict stabilization (E < 0). For each seed, the outcome was compared before and after the change. The paired double-sided McNemar precision test involves cases in which the classification has changed. The Holm correction applies to 56 comparisons of the effect of parameters (four changes at 14 depths). This is a separate family from the 56 initial H3 tests, which test the probability of stabilization against 1/2. Both studies use the same 64 seed.

Primary 1.75× one-acceleration relative to v4 led 29 Stabilization losses and zero acquisitions. The difference in shares is −45.31 pp, individual 95% CI from −59.96 to −24.61 pp, Holm-adjusted p = 0.000000179. For one decrease in amplitude, seven losses were observed without acquisitions, a difference of −10.94 pp, CI from −22.80 to +2.70 pp, Holm-adjusted p = 0.484. In the latter case, there is not enough data to separate the probability change from the variation between the samples.

Primary 6× The decrease in amplitude at each reaction rate resulted in zero changes in the classification of 64 Couples. The exact test gives p = 1, a conservative individual 95% CI of the difference in shares is from −6.62 to +6.62 pp The zero width of the initial bootstrap interval arises because all observed pair contrasts are zero. In the original table, such lines are marked `descriptive_seed_bootstrap_constant_in_sample`. To calculate the conservative difference interval, the Bonferroni-adjusted Klopper–Pearson intervals for two portions of the change in outcome were used. [Accurate pair comparisons](exact_pairs.csv) · [Method and test for D = 1](../h3-factorial/README.md)

## Mechanism within the model

In the control at D=1.75, the acceleration of the reaction to the news (the price immediately absorbs 91.94% instead of 77.10%) reduces the minute autocorrelation from 0.214 to 0.071. The old news continues less the next minute, when the dealers’ hedge, calculated at the previous price, goes to auction. To verify this explanation separately, we keep the price contribution of the hedging bids and the remaining bids in the same auction.

The joint member in the exact decomposition of the daily RV difference has a minus sign when compensating for movements. At 1.75×, it averages −0.01177 pp in v4, −0.00290 at one acceleration, −0.01038 at one decrease in amplitude, and −0.00215 at v5. The square of the price impact of hedging bids remains positive. As the depth increases, the same order moves the price weaker (the slope of the liquidity supply is proportional to D). In v5, when transitioning from 1.75× to 6×, the positive contribution of the square decreases from +0.00599 to +0.00042pp; at 6×, the joint member is −0.00153, and the indirect change in the trajectory is +0.00076pp. The average hedging effect is equal to −0.00035 pp, median −0.00053 pp Decomposition explains the average effect; a particular pair’s belonging to H3 is determined by its own difference in daily RV.

[Schedule](h3_depth_factorial.png) · [Summary of all points](summary.csv) · [Paired contrasts and intervals](contrasts.csv) · [Plan](PLAN.md).

Repeat from the root of the repository:

~~~sh
for case in v4 reaction_only amplitude_only v5; do
  v5/.venv/bin/python comparison/depth-and-news/h3-depth-factorial/run.py "$case"
done
v5/.venv/bin/python comparison/depth-and-news/h3-depth-factorial/run.py summarize
v5/.venv/bin/python comparison/depth-and-news/h3-depth-factorial/plot.py
~~~
