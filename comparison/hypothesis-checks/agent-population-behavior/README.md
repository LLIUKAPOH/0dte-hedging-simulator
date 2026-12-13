# Resistance of hypotheses to market composition and agent behavior

On the same external shocks, H1 and H2 are positive and are corrected by Holm in all 19 major settings and four steps of RV. The numerical size of both hypotheses is particularly sensitive to liquidity. H3 does not pass in any scenarios at a minute step. On longer steps, the result depends on the composition.

In table H1 and H2 are the average contrasts in pp at minute measurement. H3 is the number of daily RV reductions of 256 pairs for positive gamma at a nominal depth of 1×. In all modes, dealers update the hedge every minute. At 3 and 5 minutes, most of the decreases are confirmed in 18/19 scenarios, at 15 minutes in 17/19. At 20/40 on 15 minutes, 132 are down; there is no majority support after the amendment. At 10/50, most pairs give rise at all steps. These are the results of model scenarios, not estimates of the prevalence of such markets.

| scenarios | H1 | H2 | H3 at RV 1 | 3 | 5 | 15 |
|---|---:|---:|---:|---:|---:|---:|
| base | 0.06336 | 0.04252 | 6 | 235 | 234 | 205 |
| size50 | 0.06419 | 0.04264 | 7 | 235 | 233 | 204 |
| size200 | 0.06301 | 0.04247 | 6 | 235 | 234 | 205 |
| mix50_10 | 0.04002 | 0.02526 | 8 | 251 | 250 | 218 |
| mix20_40 | 0.25087 | 0.16814 | 0 | 154 | 156 | 132 |
| mix10_50 | 0.85616 | 0.55200 | 0 | 92 | 97 | 61 |
| mix10_50_normalized | 0.06279 | 0.04271 | 5 | 235 | 233 | 205 |
| trend0 | 0.05004 | 0.04099 | 1 | 228 | 227 | 205 |
| trend0.5 | 0.05696 | 0.04221 | 2 | 232 | 228 | 206 |
| trend2 | 0.07512 | 0.04203 | 7 | 244 | 240 | 208 |
| rev0.5 | 0.07052 | 0.03345 | 12 | 256 | 256 | 241 |
| trend0.5_rev0.5 | 0.06524 | 0.03489 | 7 | 256 | 256 | 241 |
| trend2_rev0.5 | 0.08507 | 0.03690 | 17 | 256 | 256 | 248 |
| rev1.25 | 0.05290 | 0.04392 | 1 | 202 | 202 | 197 |
| trend0.5_rev1.25 | 0.04639 | 0.04402 | 1 | 193 | 197 | 194 |
| trend2_rev1.25 | 0.06632 | 0.04460 | 6 | 215 | 211 | 198 |
| memory5_10 | 0.07075 | 0.04312 | 7 | 240 | 237 | 207 |
| memory10_20 | 0.06034 | 0.04227 | 5 | 234 | 233 | 205 |
| memory20_30 | 0.05616 | 0.04231 | 2 | 233 | 230 | 206 |

**How to read scenarios.** The base is 40 fundamentalists, 20 chartists, 20 customers, 20 dealers. size50/200 proportionally change the number with the rationing of flows, the total option position 650. mix indicates the number of fundamentalists and chartists with 20 customers and 20 dealers. The typical participant retains the size of the application. Actual depth in the mix50_10, mix20_40, mix10_50 makeup 1.25 / 0.5 / 0.25 from nominal and group flow limit chartists 10 / 40 / 50 stock 20. Control normalized retains the same depth and limit chartists at the composition of 10/50. trend is a multiplier of the size of the application chartists. rev is a multiplier of the response to an already existing price gap, the response coefficient to new information is saved. At rev=1.25, some agents can correct more than 100% of the old gap per minute. memory is the range of exponential average periods for 20 chartists; the previous range is 3–30.

**Windows and statistics.** Inside the seed for each full window is averaged three days after heating and all phases of the measurement step. H1 compares the addition to daily RV from hedge at nominal depths of 0.5× and 2×. H2 compares at these depths the increase in the increase from the penultimate hour to the last. Both tests use negative gamma. For H3, we consider a decrease in the relatively fixed hedge with a positive gamma. In each pair, external news and aggregated customer flows are the same. Depths are scenarios, the results are conditional relative to frozen v5. Differences with base are paired. For H3 estimate and change are written as fractions from 0 to 1 (multiply by 100 for percent and pp shares); h3_mean_rv_pp is the volatility difference in pp Individual intervals, p_holm. count_direction means the number of positive contrasts H1/H2 or the number of RV reductions for H3.

**Materials.** [Plan](PLAN.md), [pair-window](pairs.csv.gz), [seed contrasts](seed_contrasts.csv.gz), [assessments and changes to the base](summary.csv), [plan](PLAN-composition.md), [results of this analysis](composition.csv), [extra pairs](composition_extra_pairs.csv.gz). To play from this directory, successively run population_study.py, summarize.py and composition.py in the project environment. All 18,432 RV baseline scores matched the previous study’s archive. For all major launches, the finite returns, the preservation of money and shares, and the matching of the aggregate customer flow are checked.

**10/50 analysis.** On a five-minute RV at the same number, the initial group depth and the application limit yield 233 reductions from the total 256. Reducing the depth to a quarter only yields 50 reductions, increasing the chartists limit from 20 to 50 shares 243. Together we get together 97. In this experience, the lack of counter liquidity is already enough to change the direction of the majority. The increased flow of chartists in the small market partially compensates for the change in the share of declines.
