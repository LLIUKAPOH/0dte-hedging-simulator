# Contribution of lagging trades on reversals

At a depth of 1× with a positive gamma and a minute-by-minute hedge, the allocated mechanism corresponds to 51.1% of the average minute rV gap between the past and the current delta (pair bootstrap according to scenarios, 95% CI 49.5-52.8%). The effect refers to a given classification rule and a way of distributing interactions between minute types.

The reversal is determined before taking into account the new transaction of the dealer. We compare the sign of the actual movement of the previous auction with the sign of movement, which in the current state would cause some other bids. In the lag branch in 89.0% of such turns, the dealer’s lag application coincided with the new movement. This 45.3% all the internal minutes. A reversal here is defined for minute clearing, and the sequence of trades within a minute is not modeled.

| Price to calculate delta | Average daily RV in minutes, % | At five-minute intervals, % |
|---|---:|---:|
| Fixed hedge | 1,00440 | 1,01130 |
| Always preceding | 1,05021 | 0,99262 |
| Current only with an amplified reversal | 0,96940 | 0,98197 |
| It's only in the other minutes | 0,97276 | 0,98752 |
| Always current | 0,90071 | 0,98070 |

In each hybrid mode, the fact of the event is calculated anew from its own state and a hypothetical claim at the past price. The contribution of the rule change on amplified reversals is 0.08081 pp when we change these minutes first, and 0.07205 pp when the remaining minutes are already transferred to the current price. The average of two orders of magnitude is 0.07643 pp of a total gap of 0.14950 pp. For the 5 min RV step, the descriptive score is 0.00874 out of 0.01193 pp (73.2%). The signal uses the conditional movement of all counter applications prior to clearing. It's a diagnostic inside the simulator.

A separate arithmetic decomposition of the minute RV lag branch relative to the fixed gives +0.06342 pp of the direct contribution of transactions on the allocated minutes (of which +0.04765 from the coincidence of directions, +0.01577 from the square of the impact), −0.02789 of the direct contribution of the remaining minutes and +0.01028 of the indirect divergence of trajectories. Sum +0.04581 pp This is a different control and a different indicator than the share of the gap when changing the delta rule.

[Plan and formulae](PLAN.md) · [code](run.py) · [paired scores at 256 seed](pairs.csv) · [Average and 95% intervals](summary.csv). To launch from the root: `.venv/bin/python comparison/hedge-frequency-and-rv/h3-reversal-contribution/run.py`. Both exact additive reconciliations for all scenarios are observed, and minutely prices in the form of log returns for the three extreme modes are reconciled to four scenarios with the previous implementation. In the summary table, the columns lo and hi are individual percentile intervals (10,000 repetitions).
