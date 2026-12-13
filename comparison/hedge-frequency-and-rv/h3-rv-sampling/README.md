# H3 by hedge interval and RV sampling interval

This follow-up keeps the v5 parameters fixed at positive gamma and depth 1×. We report the original 64 seeds separately from the 256 seeds in the hedge frequency study.

**Hedge interval.** At one-minute auctions dealers rebalance every 1, 5 or 15 minutes or keep their opening hedge fixed. Each schedule produces a separate price path under the same external shocks.

**RV sampling interval.** On each existing path we sum one-minute log returns within nonoverlapping blocks of 1, 5 or 15 minutes from the open. Each of the 390 minutes belongs to exactly one block. Daily RV equals 100 times the square root of the sum of squared block returns. We average three days within each seed and use the same interval for both rules. The results apply to this starting offset and schedule.

## Pairs with lower RV and mean differences

Each cell shows the count of decreases in three-session mean RV out of 256 pairs and the mean daily RV difference in percentage points (rebalanced minus fixed). There were no ties.

| Hedge schedule | One-minute RV | Five-minute RV | 15-minute RV |
|---|---:|---:|---:|
| Once a minute | 4 · +0.048411 | 228 · −0.018763 | 192 · −0.004174 |
| Every 5 minutes | 1 · +0.019894 | 215 · −0.000029 | 0 · +0.000156 |
| Every 15 minutes | 2 · +0.017965 | 176 · −0.000013 | 153 · −0.000004 |

For minute-by-minute hedging, sampling every 5 or 15 minutes reversed the sign of the mean effect because opposite one-minute returns partly cancel within a block. On the original 64 seeds, daily RV fell in 1, 61 and 54 pairs at the three sampling intervals respectively. These counts use three-session means. At one-minute sampling, RV fell on 20 of 192 individual days and at least once for 17 of 64 seeds.

Small effects can occur frequently. With five-minute hedging and sampling, 215 of 256 pairs showed decreases, yet the mean change was only −0.000029 pp.

We examined these sampling intervals after seeing the primary H3 results. This analysis is descriptive. The [summary](summary.csv) gives individual 95% percentile intervals for means based on 20,000 bootstrap samples of whole paired seeds. Days and measurements on the same path are dependent. Means, intervals and counts come from [daily RV by seed](raw.csv).

## Reproduction

Run from the repository root with the v5 environment active.

~~~sh
python comparison/hedge-frequency-and-rv/h3-rv-sampling/run.py
(cd comparison/hedge-frequency-and-rv/h3-rv-sampling && python -m unittest discover -v)
~~~

The script verifies cash and share conservation, dealer schedules and agreement with published one-minute RV values within 10⁻¹³ pp. It checks all four rules for the 256 seeds and the fixed and minute-by-minute rules for the original 64. In `raw.csv`, `day1`, `day2` and `day3` are daily RV percentages and `mean_rv` is their average. In `summary.csv`, `wins` and `ties` count decreases and ties by seed, `days_lower` counts individual days with lower RV and `seeds_any_day_lower` counts seeds with at least one such day.
