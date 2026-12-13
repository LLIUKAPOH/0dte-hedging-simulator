# H1–H3 after SPY calibration

We recalibrated the option-free market to SPY data from April–June 2023. H1 and H2 remained significant at all four sampling intervals. At one-minute sampling their estimates fell by 43% and 34%, respectively. H3 retained its original pattern in this 256-pair study. At one minute, only two pairs showed lower RV under rebalancing. At three, five and 15 minutes a majority did.

## Main results

Dealers update the hedge every minute using the previous auction price. Under negative gamma, H1 compares the increase in daily RV at 0.5× and 2× depth. H2 compares the change in this effect between the penultimate and final hours across the same depths. H3 counts pairs with lower daily RV under positive gamma at 1× depth. Differences are in percentage points (pp) relative to holding the opening hedge fixed.

| RV interval | H1 (pp), v5 → Q2 | H2 (pp), v5 → Q2 | H3 decreases out of 256, v5 → Q2 | H3 mean change (pp), Q2 |
|---:|---:|---:|---:|---:|
| 1 minute | +0.06336 → +0.03591 | +0.04252 → +0.02803 | 6 → 2 | +0.03176 |
| 3 minutes | +0.16882 → +0.10648 | +0.04972 → +0.03379 | 235 → 219 | −0.01269 |
| 5 minutes | +0.09538 → +0.05982 | +0.03346 → +0.02316 | 234 → 220 | −0.00943 |
| 15 minutes | +0.03742 → +0.02411 | +0.01630 → +0.01089 | 205 → 202 | −0.00170 |

At one minute, the paired change in H1 was −0.02745 pp (95% CI −0.02966 to −0.02525), and the change in H2 was −0.01449 pp (−0.01763 to −0.01136). Both remained significant after Holm correction. With five-minute returns, H3 still had a majority of decreases, but the mean reduction fell below the 0.01 pp benchmark. Reductions above this benchmark occurred in 164 of 256 pairs, down from 214 in baseline v5.

## Does intraday activity explain volatility clustering?

The Q2 calibration separates quiet days from volatile days. After scaling each session by its root mean square return, the lag-one correlation of absolute returns remains small. We therefore varied the intensity of news and client orders within each day, with a 15-minute decay time. A control randomly permutes the 390 activity multipliers within each day. We keep the population and trading rules fixed. The market diagnostics below exclude options.

| Sample or specification | Mean daily RV | Lag 1, returns | Lag 1, absolute returns | Lag 1, absolute returns scaled within day |
|---|---:|---:|---:|---:|
| SPY, 61 sessions | 0.588% | −0.0097 | 0.1867 | 0.1293 |
| Q2 calibration | 0.610% | −0.0073 | 0.2055 | 0.0375 |
| With intraday activity | 0.601% | −0.0089 | 0.1956 | 0.1328 |
| Shuffled activity | 0.599% | −0.0087 | 0.1157 | 0.0465 |

Adding intraday activity gave H1 of +0.02745 pp and H2 of +0.02335 pp at one minute. At intervals of 1, 3, 5 and 15 minutes, daily RV fell in 3, 232, 231 and 207 of 256 H3 pairs. All 12 decisions agreed with the Q2 calibration. We also had to adjust between-day variation to fit the data. These changes together reduced one-minute H1 by 0.00846 pp (adjusted p < 0.001).

Shuffling only the order of the multipliers gave one-minute estimates of +0.02476 pp for H1 and +0.01952 pp for H2. At five minutes, H3 had 239 decreases compared with 231 before shuffling. None of the 12 direct paired comparisons survived Holm correction. This comparison uses one activity model and one simulation sample. The calibration uses historical SPY aggregates without dealer positions or measured hedge impacts.

## Stress tests under the alternative calibration

**Reporting scope (§2.2).** The released data contain 23 eligible non-baseline configurations and 276 decisions (23 × 3 hypotheses × 4 RV intervals). The [adjustment code](../agent-population-behavior/holm_history.py) reconstructs the excluded diagnostic in memory to preserve the original Holm family of 288 tests per model.

- **H1.** The contrast remained positive and significant in all 23 configurations at all four intervals. We varied agent composition and behavior, news intensity, exposure, intraday seasonality and time to expiry in the delta calculation.
- **H2.** The contrast remained positive and significant across all 18 eligible agent configurations including the baseline. With constant intraday news intensity the one-minute estimate was +0.0275 pp. Imposing a 120-minute floor on time to expiry in the delta calculation removed support at all four intervals. At one minute the estimate was −0.0008 pp (95% CI −0.0020 to +0.0004 pp).
- **H3.** Only two of 276 decisions differed from the original v5. With 20 fundamentalists and 40 chartists, reductions fell from 154 to 140 at three minutes and from 156 to 143 at five minutes, out of 256 pairs. Both majorities lost significance after Holm correction. The direct paired tests of changes in the shares were also inconclusive. Neither model supported H3 at any interval with a 10/50 mix, half-strength news or doubled exposure. Restoring group limits in the 10/50 mix yielded 218 decreases at five minutes under the alternative calibration.
- **Three-minute hedging and five-minute sampling.** At depth 1× using the previous price, 256 pairs showed lower RV under positive gamma (mean −0.01585 pp) and none under negative gamma (+0.02212 pp). Under positive gamma the three-minute schedule beat the one-, five- and 15-minute alternatives at all five depths from 0.5× to 1.5×. At 1× the respective mean advantages were 0.00642, 0.00465 and 0.01442 pp.
- **Current auction price.** With positive gamma, depth 1× and minute-by-minute hedging, one-minute RV fell in 256/256 pairs (−0.06419 pp). At +1,300 units with 15-minute hedging it rose in 253/256 pairs (+0.01468 pp). At five-minute sampling, one-minute hedging more often beat three-minute hedging at 1× and 2×. The three-minute advantage became inconclusive at 3.125× and persisted at 6× and 12× by less than 0.0001 pp on average. The classification of the three-minute schedule was unchanged in 115 of 120 comparisons across depth, delta rule, gamma sign and RV interval. The correction applies to the selected ten-depth grid.

## Data and reproduction

The [plan](PLAN.md) specifies 256 paired seeds from the earlier H3 study, separate from calibration. Average RV over sampling offsets within each day and then across three days per seed. The original Holm families contain 12 primary tests per model, 288 stress tests per model and 360 direct schedule comparisons. We use paired t-tests for H1 and H2, the exact sign test for H3 and the exact McNemar test for changes in the share of decreases. Decisions use a 5% familywise level. Confidence intervals are pointwise. The normal approximation for paired share differences is separate from the exact test. We compare schedules and stresses in v5 and Q2, and evaluate intraday activity on the baseline hypotheses.

- [Hypothesis tests](hypotheses.csv) · [Paired changes](paired_changes.csv)
- [Schedules versus fixed hedge](schedule_vs_fixed.csv) · [Three minutes versus other schedules](schedule_direct.csv) · [Schedule selection](schedule_winners.csv) · [Current versus previous price](current_minus_lag.csv)
- [Intraday parameters](intraday_fit.json) · [Minute paths and market diagnostics](audit.json) · [Archive checks](archive_check.json)
- In `primary_*.npz`, the RV axes are configuration, market (gamma sign and depth), RV interval, window, hedge mode and seed. In `grid_*.npz`, the axes are depth, dealer rule and sign, hedge schedule, RV interval and seed. The `rare_large` array contains the fixed and current-price rules by interval and seed. The files include labels and seed identifiers.
- From the project root, activate the v5 environment and run `python comparison/hypothesis-checks/spy-recalibrated/run.py` with a C++17 compiler available as `c++`. See the [path generator](paths.py), [paired simulations](run.py) and [statistical checks](calibrated_results.py).
