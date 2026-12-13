# H3 with delta evaluated at the current clearing price

With positive dealer gamma and rebalancing at every auction, daily RV fell in most pairs across all eligible compositions, nonzero exposures and depths tested. With 15-minute hedging the result depends on exposure and the RV sampling interval. At baseline composition, 1× depth and double exposure, one-minute RV rose in 254 of 256 pairs.

## Hedge frequency and RV sampling interval

The baseline has 40 fundamentalists, 20 chartists, 20 clients and 20 dealers at depth 1×. Dealers hold +650 option units in total and submit orders conditional on the current clearing price. For each of the 256 scenarios we average over sampling offsets and three days after a one-day warm-up. Each cell gives the number of decreases and the mean daily RV difference in percentage points (pp) relative to the fixed opening hedge.

| hedge | RV 1 min | RV 3 min | RV 5 min | RV 15 min |
|---|---:|---:|---:|---:|
| 1 minute | 256 · −0.1041 | 256 · −0.0504 | 256 · −0.0310 | 255 · −0.0104 |
| 3 minutes | 256 · −0.0231 | 256 · −0.0394 | 256 · −0.0274 | 256 · −0.0100 |
| 5 minutes | 223 · −0.0067 | 256 · −0.0193 | 256 · −0.0245 | 256 · −0.0098 |
| 15 minutes | 47 · +0.0058 | 191 · −0.0023 | 246 · −0.0051 | 256 · −0.0082 |

On the same scenarios, minute-by-minute hedging at the previous price produced 6/256 decreases at one-minute sampling and 234/256 at five minutes. Comparing the two rules directly, the current-price rule gave lower RV in 256/256 and 222/256 pairs respectively. This cohort differs from the [initial current-price experiment](../h3-current-auction/README.md) and is shared with the agent and depth studies.

## Agent composition, windows and volumes

At nominal depth 1× with minute-by-minute rebalancing, all 18 eligible population settings produced 256/256 decreases at one-, three- and five-minute sampling and 255–256 at 15 minutes. None of the 68 comparisons with the baseline (17 alternatives × 4 intervals) detected a significant change in the share of decreases. The table gives mean differences from the fixed hedge at one-minute sampling.

**Reporting scope (§2.2).** The published panel contains 66 settings and 581,632 paired records. We report 68 comparisons against the baseline. The [adjustment code](../../hypothesis-checks/agent-population-behavior/holm_history.py) reconstructs the excluded diagnostic in memory to retain all 72 comparisons in the original Holm family.

| Changed | Average change in minute RV, pp |
|---|---|
| Total population of 100 or 200 with normalized flows and exposure | −0.1041 / −0.1041 |
| Chartist lookback periods of 5–10, 10–20 and 20–30 minutes | −0.1033 / −0.1043 / −0.1049 |
| Fundamentalists / chartists at 50/10, 20/40 and 10/50 with unchanged individual order sizes | −0.0836 / −0.2208 / −0.5195 |
| 10/50 mix with baseline depth and chartist order cap restored | −0.1043 |
| 10/50 mix with only depth reduced to 0.25× or only the chartist cap raised to 50 shares | −0.5586 / −0.1017 |
| Aggregate call exposure of 0, 325, 650 and 1,300 units | 0 / −0.0572 / −0.1041 / −0.1762 |
| News intensity at 0.5× and 2× with unchanged client flows | −0.1156 / −0.1045 |
| Client orders at 0.5× and 2× with unchanged news intensity | −0.0944 / −0.1337 |

In the 10/50 mix, the number of fundamentalists falls from 40 to 10. Holding each demand slope fixed reduces effective depth to a quarter of nominal depth. Restoring the aggregate demand slope and chartist order cap brings the estimate close to baseline. With zero exposure, all three hedge rules yield identical paths.

**Exposure and infrequent hedging.** At 1× depth with a 15-minute hedge, one-minute RV fell in 117, 47 and 2 pairs at exposures of 325, 650 and 1,300 units, respectively. At 1,300 units, the mean change was +0.02590 pp (individual 95% CI +0.02439 to +0.02740 pp). In 231 pairs the increase exceeded 0.01 pp. Rebalancing this same position every minute reduced RV in all 256 pairs.

**Sampling offsets.** With one-minute hedging, a majority of pairs still showed lower RV when sampling began at the open. With 15-minute hedging and 15-minute sampling, averaging across offsets gave 256 decreases and a mean change of −0.00824 pp. Sampling only from the open gave 101 decreases and a mean change near zero. Under the one-minute baseline, one-minute RV fell in 256 pairs in the penultimate hour (mean −0.04193 pp) and 255 in the final hour (−0.03397 pp). These hourly comparisons are descriptive.

## Depth and schedule selection

At baseline composition and +650 units, minute-by-minute hedging lowered daily RV in all 256 scenarios at each of 40 depths for one-, three- and five-minute sampling. With one-minute returns, the mean reduction was 0.22765 pp at 0.5×, 0.10412 pp at 1× and 0.00939 pp at 12×. The last estimate falls below the 0.01 pp benchmark.

At one- and three-minute sampling, rebalancing every minute beat rebalancing every three minutes at every depth. At five-minute sampling, the one-minute schedule prevailed at 0.5×–1.5×. Results were inconclusive at five depths from 1.75× to 3×. The three-minute schedule beat all three alternatives at 30 depths from 3.125× to 12×. At none of these depths did the mean advantage exceed 0.01 pp against all three alternatives. With 15-minute sampling, 38 of 40 depths yielded no clear choice and the one-minute schedule beat the three-minute schedule at the remaining two.

## Statistics and reproduction

For each of two original families of 1,024 tests, 1,008 comparisons meet the population requirement. Against the fixed opening hedge, the current-price rule yielded a significant majority of RV reductions in **968 of 1,008** comparisons after Holm correction. In 597 of those 968, the absolute mean change was below 0.01 pp. Of the 40 inconclusive cases, 35 used 15-minute hedging and one-minute RV, four used 15-minute hedging and three-minute RV, and one used five-minute hedging and one-minute RV. In the direct comparison of delta rules, the current price favored lower RV in 732 cases, the previous price in 152, and 124 were inconclusive. These comparisons share the same seeds.

- [Plan](PLAN.md) · [Paired observations](pairs.csv.gz) · [Results](summary.csv). The field `wins` counts strict RV reductions under the first rule relative to the second. The field `lower_001` counts reductions exceeding 0.01 pp. Individual intervals for means use 20,000 bootstrap resamples of whole seeds. Intervals for proportions use the exact binomial method.
- [Schedule contrasts](schedule_direct.csv) · [Results at 40 depths](schedule_winners.csv) · [Population contrasts](population_contrasts.csv). Comparisons with the baseline use paired t intervals for changes in means and exact McNemar tests for changes in the share of decreases.
- The [engine](engine.py) reuses v5 shocks. The [C++ kernel](auction_kernel.cpp) aggregates orders and solves the clearing equation. The [independent check](verify_engine.py) uses individual orders and Brent’s method. See [path and accounting errors](engine_check.json) and [archive checks](run_audit.json). The largest difference from the archived fixed and lagged RV values was below 9 × 10⁻¹¹ pp. We used the archived values at matched cells.

Run these commands from this directory with the v5 Python environment active and a C++17 compiler available as `c++`.

```sh
python verify_engine.py
python run.py
python summarize.py
python population_contrasts.py
```
