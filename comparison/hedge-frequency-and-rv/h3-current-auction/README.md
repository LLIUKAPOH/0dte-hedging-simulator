# H3 and the price at which the dealer calculates delta

With positive gamma, depth 1× and minute-by-minute hedging, daily RV from one-minute returns fell relative to the fixed opening hedge in 5 of 256 pairs under the standard v5 rule and in all 256 pairs when dealer orders depended on the current clearing price. With five-minute returns, both rules produced a majority of decreases.

| RV interval | First rule minus second | Decreases / increases | Decreases / increases exceeding 0.01 pp | Mean difference in pp [individual 95% CI] |
|---|---|---:|---:|---:|
| 1 minute | Previous price − fixed hedge | 5 / 251 | 0 / 219 | +0.04480 [+0.03894, +0.05090] |
| 1 minute | Current price − fixed hedge | 256 / 0 | 256 / 0 | −0.10704 [−0.11016, −0.10392] |
| 1 minute | Current − previous price | 256 / 0 | 256 / 0 | −0.15184 [−0.15956, −0.14432] |
| 5 minutes | Previous price − fixed hedge | 235 / 21 | 216 / 15 | −0.02010 [−0.02203, −0.01807] |
| 5 minutes | Current price − fixed hedge | 256 / 0 | 255 / 0 | −0.03208 [−0.03319, −0.03098] |
| 5 minutes | Current − previous price | 224 / 32 | 82 / 0 | −0.01198 [−0.01424, −0.00984] |

Each scenario contributes a three-session average after burn-in. Five-minute RV averages all five sampling offsets first. Sampling only from the open gave 231 and 256 reductions versus the fixed hedge and 193 of 256 favoring the current price in a direct comparison. There were no ties. After Holm correction across six primary tests, only the baseline v5 rule with one-minute sampling lacked support for a majority of decreases (p = 1). All five other adjusted p-values were below 2.4 × 10⁻³⁶.

## Interpretation

In v5, dealers know their order sizes before the auction. Under the alternative rule, orders depend on the clearing price. A higher price increases the delta of a long call, so the dealer offers more shares at the same auction. A lower price creates buying pressure. News parameters, trading times, variance estimation and settlement are unchanged. This price convention alone reverses the one-minute H3 result at this depth and gamma sign. Assessing real dealer behavior would require independent order and execution data.

## Data and reproduction

- The [plan](PLAN.md) predates the main run. [Paired RV values](pairs.csv) cover 256 seeds, two sampling intervals and two offset conventions, in percent per session.
- [Comparisons and counts](summary.csv) include exact binomial intervals for shares and percentile intervals for mean differences from 20,000 bootstrap samples of whole seeds.
- [Simulation](run.py) uses v5 for the previous-price and fixed rules. The current-price variant replaces only the order calculation and clearing call in memory. The [auction solver](auction_rule.py) finds the unique root by bisection. The [summary script](summarize.py) reads the saved pairs.
- The [audit](audit.json) verifies common shocks and maximum errors across 399,360 auctions including burn-in. The solved and realized log-price changes differed by less than 2.1 × 10⁻¹⁷. On three seeds, an independent aggregate demand calculation and scalar Brent solver agreed within 6 × 10⁻¹⁵ pp across all three rules, both intervals and both offset conventions.

Run from the repository root with the v5 environment active.

```sh
python comparison/hedge-frequency-and-rv/h3-current-auction/run.py
python comparison/hedge-frequency-and-rv/h3-current-auction/summarize.py
```
