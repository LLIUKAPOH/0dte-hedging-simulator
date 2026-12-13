# Where did the H3 threshold shift come from?

We ran four parameter combinations under two hedging rules at 14 depths with 64 paired seeds (7,168 runs). Positive gamma, contracts, opening hedges and rebalancing rules were identical across settings. D = 1 denotes baseline auction depth. We used frozen parameters from both releases. The two original settings reproduced the v4 and v5 results across the grid. At D = 1 we checked both intermediate settings against the earlier decomposition.

| Setting | First majority | First significant H3 depth | Declines at 1.75× | Declines at 6× |
|---|---:|---:|---:|---:|
| v4 | 1.5× (34/64) | 1.75× | 45 | 64 |
| Faster response only | 4× (38/64) | 6× | 16 | 45 |
| Lower amplitude only | 1.75× (38/64) | 2× | 38 | 64 |
| v5 | 4× (36/64) | 6× | 11 | 45 |

We applied an exact one-sided binomial test to the sign of rebalanced minus fixed RV and corrected 56 tests using Holm at α = 0.05. At 45/64 declines, adjusted p ≈ 0.028. At 2× with reduced amplitude alone, 46/64 declines gave p ≈ 0.012. Expanding the family from 28 to 56 tests changed adjusted p-values but preserved the first significant depths in v4 and v5. Each setting retained support at every higher tested depth through 12×. The transition can lie between grid points.

## Paired changes in classification

After reviewing the results we tested whether changing a news parameter altered the probability of stabilization (E < 0). For each seed we compared the indicator before and after the change. The two-sided exact McNemar test uses discordant pairs. Holm adjustment covers 56 comparisons (four changes at 14 depths), separate from the 56 original H3 tests against 1/2. Both studies use the same 64 seeds.

At 1.75×, speeding up the response alone relative to v4 cost 29 stabilizations and gained none. The share changed by −45.31 pp (pointwise 95% CI −59.96 to −24.61 pp, Holm-adjusted p = 0.000000179). Reducing amplitude alone cost seven stabilizations and gained none, a change of −10.94 pp (CI −22.80 to +2.70 pp, Holm-adjusted p = 0.484). The latter estimate remains inconclusive.

At 6×, reducing amplitude at either response speed changed none of the 64 classifications. The exact test gives p = 1 and the conservative pointwise 95% interval spans −6.62 to +6.62 pp. All observed paired contrasts equal zero, so the original bootstrap intervals have zero width. We flag these rows as `descriptive_seed_bootstrap_constant_in_sample`. Conservative intervals combine Bonferroni-adjusted Clopper–Pearson bounds for gains and losses. [Exact paired comparisons](exact_pairs.csv) · [Method and D = 1 results](../h3-factorial/README.md)

## Mechanism within the model

At D = 1.75 in the control market, raising immediate news absorption from 77.10% to 91.94% reduces minute autocorrelation from 0.214 to 0.071. A smaller part of the initial move persists until the next auction, when dealers execute orders based on the previous price. We record separate price contributions for dealer and other orders in each auction.

The cross term in the exact daily RV decomposition is negative when hedging offsets other flows. At 1.75× it averages −0.01177 pp in v4, −0.00290 with faster response alone, −0.01038 with reduced amplitude alone and −0.00215 in v5. The squared hedge impact stays positive. As liquidity supply scales with D, the same order moves prices less. In v5 the squared term falls from +0.00599 pp at 1.75× to +0.00042 pp at 6×. At 6× the cross term is −0.00153 pp and the indirect path contribution is +0.00076 pp. The mean effect is −0.00035 pp and the median is −0.00053 pp. Individual H3 classifications depend on each pair’s own daily RV difference.

[Plot](h3_depth_factorial.png) · [Summary of all points](summary.csv) · [Paired contrasts and intervals](contrasts.csv) · [Plan](PLAN.md).

Run the following commands from the repository root.

~~~sh
for case in v4 reaction_only amplitude_only v5; do
  v5/.venv/bin/python comparison/depth-and-news/h3-depth-factorial/run.py "$case"
done
v5/.venv/bin/python comparison/depth-and-news/h3-depth-factorial/run.py summarize
v5/.venv/bin/python comparison/depth-and-news/h3-depth-factorial/plot.py
~~~
