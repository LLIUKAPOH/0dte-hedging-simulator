# Sensitivity of H1–H3 to the RV sampling interval

The 256 v5 scenarios reproduce the pattern at one-minute sampling. With short gamma, hedging raises daily RV more in the shallow market, and the gap widens in the final hour. With long gamma at baseline depth, only 6 of 256 scenarios show lower one-minute RV. Sampling the same price paths less frequently gives a majority of declines.

| RV interval (min) | H1, daily gap (pp) | H2, final-hour change in gap (pp) | H3, declines at 1× | Mean long-gamma RV change (pp) | Declines over 0.01 pp |
|---:|---:|---:|---:|---:|---:|
| 1 | +0.06336 | +0.04252 | 6/256 | +0.04158 | 0/256 |
| 3 | +0.16882 | +0.04972 | 235/256 | −0.02698 | 224/256 |
| 5 | +0.09538 | +0.03346 | 234/256 | −0.01971 | 214/256 |
| 15 | +0.03742 | +0.01630 | 205/256 | −0.00458 | 71/256 |

Dealers always rebalance every minute. Each scenario averages RV across sampling offsets and three days with shared external shocks across hedge rules. One-minute sampling has a single offset. The original 64 scenarios gave H1 = +0.06207 pp, H2 = +0.03670 pp and H3 = 1/64. For the 256 scenarios at one-minute sampling, individual 95% intervals were [0.05819, 0.06853] pp for H1, [0.03559, 0.04946] pp for H2 and [0.86%, 5.03%] for H3. After Holm correction over 12 tests, H1 and H2 hold at all four intervals. H3 holds at three, five and 15 minutes only.

At one-minute sampling, hedging increased daily RV by 0.07186 pp at 0.5× depth and 0.00850 pp at 2×. The difference gives H1. The effect grew by 0.04484 and 0.00232 pp of hourly RV from the preceding to the final hour. Their difference gives H2. The 0.01 pp cutoff is descriptive. At 15 minutes, 205 pairs show a decline but only 71 exceed the cutoff.

## Replication of hedge schedule comparisons

We compare 320 cells across two independent samples of 256 scenarios each, sampling from the open. Within each sample, Holm correction covers 960 comparisons of three-minute hedging against one-, five- and 15-minute hedging. Classifications agree in 255 cells. Three-minute hedging beats all alternatives in both samples in three cells, all with positive gamma, five-minute RV and depth 0.5×, 0.75× or 1×. Both samples favor at least one alternative in 193 cells and are inconclusive in 59. Of 65 changes, 64 move from inconclusive to favoring an alternative. With negative gamma, 0.5× depth and three-minute RV, the three-minute schedule beats 15-minute hedging in 175/256 earlier pairs and 157/256 new pairs. Adjusted p rises from 0.00000164 to 0.07597. The advantage over one- and five-minute hedging persists.

The 320 cells use synchronized hedging and sampling from the open. The new grid with both sampling rules uses a separate family of 1,920 direct comparisons. The earlier grid lacks estimates averaged across offsets for some cells. Daily outcomes for the new sample were known before this analysis. This study adds hourly contrasts.

[Plan](PLAN.md) · [12 H1–H3 tests with intervals and p-values](hypotheses.csv) · [Window and depth scores](window_effects.csv) · [Paired RV by scenario](window_pairs.csv) · [Direct comparisons of both samples](open_direct.csv) · [Comparison of 320 classifications](open_winners.csv)

Run from the repository root.

~~~sh
v5/.venv/bin/python comparison/hypothesis-checks/h3-rv-report-check/run.py
~~~

The script checks daily and hourly one-minute RV for two control seeds against `v5/results/replications.csv`. It checks 6,144 daily RV values across the new scenarios and all four intervals against the archived panel to within 10⁻¹³ pp and saves 9,216 paired window values. Schedule comparisons use the original CSVs from both samples.
