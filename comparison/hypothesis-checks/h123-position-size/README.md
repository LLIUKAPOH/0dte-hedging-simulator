# How Dealer Position Size Affects H1, H2, and H3

Only changed **Total position size of 20 dealers in 0DTE calls**. The position is expressed in units of the underlying asset, taking into account the contract multiplier. The parameter in v5 is `market.OPTION_UNITS`. For the H1 and H2, dealers sold the call, for the H3 they bought it. The table shows the position module. Base equals 650. Level 812.5 is added to the five dimensions of the [previous experience with H1](../h1-position-size/README.md)To test five alternatives beyond the base.

**At all six points, both series supported H1 and H2. For H3, in each variant, less than half of the pairs were given a decrease in minute RV.** These decisions relate to full execution at the minute auction and settlement of delta at the previous price.

| Position module | H1, A | H1, B | H2, A | H2, B | H3, A of 128 | H3, B of 128 |
|---|---:|---:|---:|---:|---:|---:|
| 325 | +0,0093 | +0,0088 | +0,0069 | +0,0064 | 14 | 14 |
| 487,5 | +0,0283 | +0,0274 | +0,0160 | +0,0162 | 5 | 3 |
| **650 (base)** | +0,0578 | +0,0566 | +0,0301 | +0,0321 | 2 | 2 |
| 812,5 | +0,0969 | +0,0996 | +0,0472 | +0,0571 | 0 | 0 |
| 975 | +0,1509 | +0,1508 | +0,0791 | +0,0854 | 0 | 0 |
| 1 300 | +0,2863 | +0,2853 | +0,1581 | +0,1564 | 0 | 0 |

- H1 shows how much more the minute-by-minute hedge increases the daily RV at a depth of 0.5× compared to 2×. Control keeps the hedge from opening.
- H2 shows how the gap between hedge effects at these depths changed as the hour passed from the penultimate to the last. H1 and H2 are the percentage point RV of the corresponding window.
- H3 considers scenarios in which at a depth of 1×day RV with a minute-by-minute hedge is lower than with a fixed one. Everywhere we use minute log returns. There was no match between the two RVs.

Series A uses 128 scenarios from previous H1 experiences. In Series B, there are 128 other scenarios. Within each series, external shocks coincide between variants of the same scenarios. The three days after heating are averaged within scenarios. In the original [v5](../../../v5/results/tests.json) at 650 used by 64 Scenarios, therefore, point estimates are different. Additional testing preserves the initial formulation of the hypotheses.

## Statistical verification

[Plan](PLAN.md) It sets one Holm correction to 36 one-sided checks at 5%. For all 12 H1 and 12 H2 tests, the adjusted p does not exceed 0.000023. In all cases, the lower bounds of the individual 95% t-intervals and bootstrap intervals are positive. Estimates remain positive with the elimination of each scenario in turn. In 12 accurate H3 tests, the corrected p is 1. The maximum reduction rate is 14/128, or 10.94%, with an individual exact 95% interval of 6.11% to 17.67%. Dependence between neighbouring sizes has not been formally tested.

[Paired data](pairs.csv) contain one line per combination of series, size and scenarios. Prefixes are used for depths of 0.5× and 2× with negative gamma `thin` and `deep`for 1× If you have a positive gamma, `long`. Each branch has a hedge mode and a window. In [test](summary.csv) column `estimate` contains the average contrast in pp for H1 and H2 or the fraction for H3. H3 field `statistic` It contains the number of decreases. Boundaries `ci_low` and `ci_high` individually, `reject` exploit `p_holm`.

## Where are the boundaries of withdrawal

In these calculations, the stability is checked by the size of the position. Other assumptions may change the conclusion more.

- [Execution of the application](../four-market-checks/03-execution/README.md). In a separate series, the price limit, together with the spread, changes the sign of the minute H1. The spread itself, with the previous size of the application, does not give such an effect.
- [Distribution strike](../four-market-checks/02-strikes/README.md). At the same 650 units, the five strike distribution reduces the H2 score by about 93%. The sign remains positive.
- [Price for delta](../../hedge-frequency-and-rv/h3-current-auction/README.md). The switch to the current auction price changes the frequency of decreases with a positive gamma from 5/256 to 256/256 in a separate series.
- [Comparison with SPY](../four-market-checks/04-empirical/README.md). Based on these simulations, it is not possible to estimate the actual value of the effect of dealer transactions on SPY.

## How to repeat

From the root of the project after installation [dependencies v5](../../../v5/requirements.txt) Execute commands in an activated Python 3.12 environment.

~~~sh
python comparison/hypothesis-checks/h123-position-size/run.py
python comparison/hypothesis-checks/h123-position-size/verify.py
~~~

[Calculation](run.py) compares 1,152 initial RV values and 640 previous paired H1 contrasts, then records [check-ups](checks.json). [Verification of the CSV](verify.py) It launches separately. It recovers all contrasts from RVs, confidence intervals, p and Holm solutions without calling a simulator.

Code and text prepared with the help of [OpenAI Codex](https://openai.com/codex/).
