# At what depth does hedging with positive gamma reduce RV?

Under positive gamma in v5, one-minute hedging lowered daily realized volatility (RV) relative to a fixed opening hedge in a significant majority of pairs at **5.625×** and every tested depth thereafter through **12×**. For **5- and 15-minute hedging**, the share of decreases never exceeded half at any of the 40 depths.

## Comparison with the fixed opening hedge

A negative difference indicates lower daily RV with rebalancing. We report mean differences in percentage points (pp) and confidence intervals for those means. The threshold depends on the share of decreases.

| Hedge interval | First significant majority | Depth evaluated | Pairs with lower RV | Mean change in pp [95% CI] | Holm-adjusted p |
|---|---|---:|---:|---:|---:|
| 1 minute | 5.625× | 5.625× | 156/256 (60.9%) | −0.00031135 [−0.00045196, −0.00016889] | 0.0331 |
| 5 minutes | Not achieved | 12× | 125/256 (48.8%) | +0.00000363 [−0.00005540, +0.00006253] | 1 |
| 15 minutes | Not achieved | 12× | 118/256 (46.1%) | +0.00005823 [+0.00000051, +0.00011616] | 1 |

For one-minute hedging, the first observed majority was 131/256 at 4.125×. At 5.5×, the count reached 154/256 (Holm-adjusted p = 0.0805). Restricting the correction to the original 14 depths gave a first significant majority at 6× (162/256). At 12×, RV fell in 192/256 pairs (75.0%), with a mean change of −0.00035641 pp [−0.00041624, −0.00029745]. The average reduction was small even where decreases occurred frequently.

## Less frequent versus one-minute hedging

In two-sided sign tests, both less frequent schedules yielded lower RV than one-minute hedging in a significant majority of pairs at all depths from 0.5× to 1.25×. One-minute hedging had a significant advantage over five-minute hedging from 2.5× onward and over 15-minute hedging from 2.25× onward. Intermediate depths were inconclusive after correction. At 2.25×, one-minute hedging beat 15-minute hedging in 161 of 256 pairs, although the mean difference (15 minutes minus one minute) was close to zero at −0.00008288 pp [−0.00099802, +0.00075436].

| Comparison | Lower RV at 0.5× | Mean difference in pp [95% CI] | Lower RV at 12× | Mean difference in pp [95% CI] |
|---|---:|---:|---:|---:|
| 5 min against 1 min | 254/256 | −0.17023 [−0.18833, −0.15272] | 71/256 | +0.000360 [+0.000286, +0.000433] |
| 15 min against 1 min | 256/256 | −0.18217 [−0.20088, −0.16405] | 62/256 | +0.000415 [+0.000334, +0.000496] |

For each seed we subtracted the schedule difference at 0.5× from the difference at 12×. The mean shift was +0.17059 pp [0.15310, 0.18871] for five-minute hedging (positive in 254/256 pairs, Holm-adjusted p ≈ 1.14·10⁻⁷⁰) and +0.18258 pp [0.16445, 0.20133] for 15-minute hedging (256/256, Holm-adjusted p ≈ 3.49·10⁻⁷⁵). The endpoint comparison allows for nonmonotonic changes between depths. At 0.5×, less frequent rebalancing improved on one-minute hedging, yet no dynamic schedule reduced RV relative to a fixed hedge in any pair.

## Design and verification

The [plan](PLAN.md) was recorded in commit `f42ac09` before the grid run. We used 256 seeds (45000000–45000255), frozen v5 parameters, the standard previous-price delta rule, positive gamma and baseline market shocks. At 40 depths from 0.5× to 12×, we computed daily RV from all 390 one-minute log returns regardless of schedule. We discarded the first session and averaged the next three per seed. The 40 depths × 256 seeds × 4 rules produced 40,960 paths with 256 independent seeds per cell.

We used a one-sided exact sign test against the fixed hedge and two-sided tests for direct schedule and endpoint comparisons. Holm correction covers all 202 tests at α = 0.05, including the two endpoint tests. Individual 95% intervals for means use 20,000 paired bootstrap samples of whole seeds. Checks cover panel completeness, trade timing and cash and share conservation. At 1×, all 1,024 path results matched the [frequency experiment](../h3-frequency/README.md) exactly. This follow-up reuses earlier seeds. Thresholds apply to the tested grid and sample size.

[Average effects and intervals at each depth](tables.md) · [Schedule vs. fixed hedge](vs_frozen.png) · [Schedule vs. minute-by-minute](vs_minute.png) · [All 200 point comparisons](summary.csv) · [Paired contrasts between extreme depths](endpoints.csv) · [Thresholds for both grids](cutoffs.csv) · [Reference values of RV](raw.csv).

Run from the repository root.

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency-depth/run.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency-depth/summarize.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency-depth/plot.py
~~~
