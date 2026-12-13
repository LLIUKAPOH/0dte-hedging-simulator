# What Changes Mixed Gamma Dealers

Each of the 20 dealers has its own random sign, and the absolute sizes of positions remain the same. In a simultaneous hedge of the same call series, all dealers see one delta. If it has changed to d since the previous hedge, the dealer with the position u applies −u·d. Therefore, **The price is the amount of signed items**, and for the turnover of dealers - the sum of their absolute sizes. In the model, significant transactions are possible at an unchanged price.

## Main slice

Depth 1×, regular news, hedge once every 3 minutes, daily RV on five-minute returns with phase averaging. In a fixed strategy, the average daily RV is 1.01885%. The difference is given in pp, dynamic hedge minus fixed. A positive difference means an increase in RV.

| Probability of a plus at the dealer | Decreases/Elevations/Coincidences | Average difference | Decreases/increases over 0.01 pp |
|---|---:|---:|---:|
| 0% | 0 / 256 / 0 | +0,03686 | 0 / 256 |
| 25% | 2 / 254 / 0 | +0,01771 | 0 / 204 |
| 50% | 125 / 129 / 2 | −0,00013 | 23 / 18 |
| 75% | 254 / 2 / 0 | −0,01500 | 198 / 0 |
| 100% | 256 / 0 / 0 | −0,02706 | 256 / 0 |

For 50/50, an individual 95% average difference interval is from −0.00106 to +0.00081 pp, p after Holm 0.789. For 25% and 75%, both adjusted p is below 0.001. At 50/50 in this slice, all 125 portfolios with positive net weight decreased RV, all 129 with negative weight increased, and two more were neutral. The operating threshold of 0.01 pp crossed 41 of the 256 scenarios.

## Sensitivity

- At 50/50, the average effect is below the threshold of 191 of 192 combinations (4 depths × 3 news forces × 4 frequencies hedge × 4 steps RV). Depth exception 0.5×, newsletter 0.5× and minute hedge with minute RV gives +0.01057 pp Median only +0.00104, elevations 137/256, individual 95% average interval [0,00667; 0,01446]. The interval includes the threshold, which is the search result. In direct comparisons of three minutes with each of the other three intervals, the average difference at 50/50 is between −0.00579 and +0.00225 pp.
- For hedge 3 / RV 5, the advantage of negative gamma (p = 25%) gives an average growth, positive (p = 75%) - a decrease for all 12 combinations of depth and news. With conventional news, switching from a depth of 0.5× to 6× reduces the effect from +0.03759 to +0.00271 pp and from −0.02727 to −0.00267 pp, respectively. Deep down 1× p=75% Doubling the news changes the effect of −0.01500 before −0.01600 pp, reducing the news by half - to −0.01265.
- The step of observation can change direction. At 75% plus, depth of 1×, conventional news and a three-minute hedge, the average difference at RV 1/3/5/15 is +0.00637 / −0.01339 / −0.01500 / −0.00508 pp
- With ordinary news and minute trading with minute measurement, the contrast of depths 0.5× and 2× for the daily effect (H1) is equal to +0.06231 pp for a homogeneous minus and +0.00545 at 50/50. To change the effect from the penultimate hour to the last (H2) values of +0.04268 and +0.00316 pp, respectively. Positive contrasts in the mixed composition are noticeably weaker here.
- For 50/50 In general, dealers trade on average 2193 conditional shares per day (the amount of absolute dealer transactions), after mutual offset in each auction remains 390 stock for the day. The average absolute deviation from the fixed price is 0.00069%. The average change in total trading volume is +1120 Shares per day, average daily P&L dealerships - about −0.01 a model monetary unit. That's the portfolio average.
- In a separate control with a precisely zero weighted position and a simultaneous hedge, prices reproduced a fixed regime at the gross turnover of dealers near the 2195 shares on a day (hedge) 3). If the same dealers hedge at different minutes of the cycle, about 607 shares per day remain after the offset, the average absolute price divergence is 0.00078%. The effect on a five-minute RV is small: +0.00007 pp, no pair has overcome 0.01 pp For a random constant composition of 50/50, the separation gives −0.00014 pp. With a new draw before each day, the average difference is about +0.00049 pp at both schedules.

## How to reproduce

From the root of the project in the environment with NumPy, SciPy and Pandas run sequentially:

~~~sh
.venv/bin/python comparison/dealer-hedging/mixed-dealer-gamma/run.py
.venv/bin/python comparison/dealer-hedging/mixed-dealer-gamma/timing.py
.venv/bin/python comparison/dealer-hedging/mixed-dealer-gamma/summarize.py
~~~

- PLAN.md and PLAN-timing.md are basic and additional check plans. market_mixed.py expands the experimental copy of h3-frequency/market_frequency.py with position signs and phases of each dealer, counts the gross flow and summarizes options positions separately for each seed. run.py compares all common outputs on two homogeneous signs and five schedules with the previous engine, checks balances and minutes of transactions.
- positions.csv - all signed portfolios of the main grid. pairs.csv.gz - 312,320 lines, including fixed control and exact neutrality. The line key: seed, p, depth, news, hedge, rv_step. hedge=0 indicates a fixed hedge; p=neutral denotes a separate control. The other ps are probabilities plus, one draw for all scenarios. Dealer weights increase from 0.025 to 0.075. The number of pluses may differ from the total weight of pluses.
- primary.csv – three main tests. grid.csv – effects relatively fixed and additional metrics. direct.csv – RV difference in a hedge 3 minutes minus RV at the interval from the column hedge. depth_hours.csv – paired H1/H2. net_sign.csv – cut 50/50 in sign of actual net weight. In these files, lower and higher consider differences above the computational tolerance of 1e−12 pp; lower_01 and higher_01 - differences strictly above the working threshold. ci_low and ci_high are individual 95% t-intervals of the average, the Holm correction refers to the p of the main three tests.
- timing.csv.gz and timing_summary.csv - data and summary of the spaced hedge and daily change of composition. In timing.py, each dealer is assigned a constant phase within the cycle while maintaining its individual frequency. summarize.py compares matching modes with the main calculation.
- The three trading days after warming up and shifting of the RV clock are averaged within a single seed. Volumes and P&L are averages per day. Price divergence is an absolute deviation from the simultaneous price in a fixed hedge, as a percentage of it. These indicators are repeated along the lines rv_step of the same path.

The conclusions relate to the linear auction v5, one series of options, unchanged absolute sizes of positions and a given rule for the assignment of marks. The depth determines the slope of the liquidity supply. The model does not have an observable order book of queues, and the proportions of long and short dealers are set here as experimental scenarios.
