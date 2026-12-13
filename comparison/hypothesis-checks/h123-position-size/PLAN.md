# Check H1, H2 and H3 on a common grid of position sizes

December 13, 2026. A plan for this additional experience is written before it launches. Already known [start-up](../../../v5/results/tests.json), [five-point1](../h1-position-size/README.md) and [separate checks on 325, 650 and 1,300 units](../spy-recalibrated/hypotheses.csv). Original [protocol](../../../v5/docs/PROTOCOL.md) And his decisions are preserved.

## What we change

One parameter is the total position module of all 20 dealers in 0DTE calls, expressed in units of the underlying asset, taking into account the multiplier. In the simulator, it's `market.OPTION_UNITS`. The five levels are taken from the previous H1 test. Point 812.5 lies midway between base 650 and 975. There are six levels in total, five of them besides the base.

| Position multiplication | 0,50 | 0,75 | 1,00 | 1,25 | 1,50 | 2,00 |
|---|---:|---:|---:|---:|---:|---:|
| Position module | 325 | 487,5 | 650 | 812,5 | 975 | 1 300 |

The sign is always negative for H1 and H2, positive for H3. The dealer weights, the depths within each hypothesis, the rest of the v5 parameters, and all the rules are the same on the six levels. No new fits. One hundred participants, one strike at the opening of the day, hedge once per minute at the previous price or save the hedge from the opening, full execution. The scenarios have four sessions of 390 minutes. Exclude the first, then average within scenarios three sessions.

## We believe

For RV windows, we sum up the squares of minute log returns, extract the root and multiply by 100, getting `100 × sqrt(sum(r²))`. For each depth and each window, E is the average for the three sessions of an active hedge RV minus the same RV for a fixed hedge.

- H1. The average E difference for the whole day is 0.5× and 2× positive.
- H2. For each depth, take E of the last hour [330, 390) minus E of the previous [270, 330). The average difference of 0.5× and 2× is positive.
- H3. At 1× and with a positive gamma, the proportion of scenarios with E for the whole day is strictly below zero among non-zero differences exceeds 1/2.

Two series of 128 independent scenarios. Series A reproduces numbers 113710000–113710127 from the H1 check. Series B uses other numbers 113730000-113730127. On each issue, external shocks are common to all sizes, depths, signs, and strategies. We do not combine the series and do not consider the size of the position as independent observations.

## Rules of withdrawal and verification

For H1 and H2, we use one-sided t-tests for paired differences with a zero border, for H3, we use an exact one-sided test with a 1/2 border. The null hypotheses include a boundary and lower values. Level 5%, one Holm correction on all 36 tests of this experience (two series, six levels, three hypotheses). Individual two-way 95% intervals, for the shares are accurate. For averages, we check asymmetry, Tukey emissions, estimates with the alternate exclusion of one scenario and a bootstrap of 10,000 samples of entire scenarios. Keeping all observations. The solution is compared with the original at each level. Neighboring levels are not formally compared.

Verify the original paired RVs for 64 scenarios with 650. In five general levels, check the compliance of all 640 H1 contrasts with the previous A series. We check the number of minutes, balances, no intraday hedge orders in control, the same returns in fixed mode at different sizes and recalculate the statistics from the stored observations. In the catalog of the experiment, we save the plan, code, average RVs by modes and windows, paired differences, a summary of tests and reconciliation results.

Prepared with assistance [OpenAI Codex](https://openai.com/codex/).
