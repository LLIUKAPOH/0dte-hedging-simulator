# H2 and hourly window boundaries

**H2 remains positive at one-, three-, five- and 15-minute sampling, but the window boundaries affect its size.** At 15 minutes, using three complete blocks instead of a full hour reduces H2 from **+0.01630 to +0.00587 pp**, about 64%. The confidence interval for the paired change lies entirely below zero.

In v5, short-gamma dealers rebalance every minute or hold their opening hedge fixed. For each of the 256 previously studied seeds (48,000,000–48,000,255), we subtract fixed-hedge RV from dynamic-hedge RV in each hour. H2 compares the change in this effect from the penultimate to the final hour at 0.5× versus 2× depth. We average the three post-warm-up days and all sampling offsets within each seed. Each scenario contributes one observation.

## Estimates under two boundary rules

Estimates are in percentage points of hourly RV. Brackets give individual two-sided 95% t intervals. The last column uses paired differences on the same 256 paths.

| RV interval | Coverage, full/equal | Full-hour H2 | Equal-block H2 | Equal minus full |
|---:|---:|---:|---:|---:|
| 1 minute | 60/60 min | +0.04252 [0.03559, 0.04946] | Same estimate | 0 by definition |
| 3 minutes | 60/57 min | +0.04972 [0.04019, 0.05924] | +0.04396 [0.03547, 0.05245] | −0.00576 [−0.00798, −0.00354] |
| 5 minutes | 60/55 min | +0.03346 [0.02688, 0.04004] | +0.02458 [0.01982, 0.02934] | −0.00888 [−0.01170, −0.00606] |
| 15 minutes | 60/45 min | +0.01630 [0.01220, 0.02039] | +0.00587 [0.00441, 0.00732] | −0.01043 [−0.01373, −0.00713] |

All seven distinct one-sided tests of positive H2 have Holm-adjusted p ≤ 6.57 × 10⁻¹⁴. A separate family of three two-sided tests compares the rules directly. Holm-adjusted p-values for three, five and 15 minutes are 6.35 × 10⁻⁷, 6.18 × 10⁻⁹ and 6.18 × 10⁻⁹, respectively. The [results](results/h2.csv) include full-precision p-values and individual percentile intervals from 20,000 bootstrap samples of entire seeds.

**Window definitions.** The two hours run from 14:00 to 15:00 and 15:00 to 16:00 New York time. Minutes run from 0 to 59 within each hour. The range `[a,b)` includes minutes a through b−1. For interval k and offset q, the full-hour rule clips the first and last blocks at the hour boundaries. For k > 1 the equal-block rule keeps `[q, q+60−k)`, dropping q minutes at the start and k−q at the end. This leaves 60/k−1 full blocks, or 19, 11 and 3 blocks for k = 3, 5 and 15.

At k = 15 the final-hour window covers 15:00–15:45 for q = 0, 15:07–15:52 for q = 7 and 15:14–15:59 for q = 14. Apply the same offsets from 14:00 for the preceding hour. Every offset excludes the last minute, and offset zero excludes an entire final block. The [coverage table](results/phase_coverage.csv) gives retained boundaries, omitted minutes and block lengths. This contrast combines shorter coverage and a different choice of minutes. It cannot isolate either effect.

**One-minute benchmark.** At k = 1 we keep all 60 minutes to preserve baseline H2. Applying the previous equal-block function literally would retain 59 minutes, excluding 14:59–15:00 and 15:59–16:00. This gives H2 = +0.03899 [0.03264, 0.04534] pp and a paired change of −0.00353 [−0.00484, −0.00223] pp from the full hour. These two descriptive estimates have no p-values.

## Reproduction and verification

We recorded the [plan](PLAN.md) before computing equal-block hourly results. The [paired data](data/phase_pairs.csv) contain all 50,176 combinations of seed, depth, window, interval, offset and rule. Each row holds fixed and dynamic RV averaged over three days. The 1,024 [seed contrasts](data/seed_h2.csv) reproduce all intervals and tests. In `results/h2.csv`, `H2_7` tests positive H2, `shift_3` compares the rules and `literal_equal_59` marks the descriptive 59-minute check.

Run these commands from the repository root using the v5 environment.

~~~sh
v5/.venv/bin/python -m unittest discover -s comparison/hypothesis-checks/h2-hour-boundaries
v5/.venv/bin/python comparison/hypothesis-checks/h2-hour-boundaries/run.py
v5/.venv/bin/python comparison/hypothesis-checks/h2-hour-boundaries/run.py --summary-only
~~~

The first command tests each of the 60 minutes with a single impulse at every offset and checks cancellation of opposing moves. A full run independently verifies block returns from differences in cumulative log prices to within 10⁻¹³ pp. All 8,192 full-hour RV estimates averaged across offsets match the [archive](../h3-rv-report-check/window_pairs.csv) exactly. All four full-hour H2 estimates, pointwise 95% t intervals and raw p-values match the [earlier tests](../h3-rv-report-check/hypotheses.csv). The two studies use different correction families.

Run `v5/.venv/bin/python comparison/hypothesis-checks/h2-hour-boundaries/verify_v5.py` for an independent check using `v5.market.simulate_batch`. Maximum absolute differences were 4.44 × 10⁻¹⁶ pp across 100,352 offset-specific RV values and 5.55 × 10⁻¹⁶ pp across 2,304 seed-level H2 contrasts.
