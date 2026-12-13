# How Dealer Position Size Affects H1, H2, and H3

We vary only the **aggregate 0DTE call position of the 20 dealers**, expressed in units of the underlying after applying the contract multiplier. Dealers sell calls for H1 and H2 and buy them for H3. The table gives the absolute value of `market.OPTION_UNITS`. Adding 812.5 to the [five sizes tested for H1](../h1-position-size/README.md) gives five alternatives to the 650-unit baseline.

**Both series support H1 and H2 at all six sizes. Fewer than half the pairs show a decline in one-minute RV for H3 at any size.** Dealers calculate delta at the previous price and execute their orders in full at each minute auction.

| Absolute position | H1, A | H1, B | H2, A | H2, B | H3, A of 128 | H3, B of 128 |
|---|---:|---:|---:|---:|---:|---:|
| 325 | +0.0093 | +0.0088 | +0.0069 | +0.0064 | 14 | 14 |
| 487.5 | +0.0283 | +0.0274 | +0.0160 | +0.0162 | 5 | 3 |
| **650 (base)** | +0.0578 | +0.0566 | +0.0301 | +0.0321 | 2 | 2 |
| 812.5 | +0.0969 | +0.0996 | +0.0472 | +0.0571 | 0 | 0 |
| 975 | +0.1509 | +0.1508 | +0.0791 | +0.0854 | 0 | 0 |
| 1 300 | +0.2863 | +0.2853 | +0.1581 | +0.1564 | 0 | 0 |

- H1 compares the effect of minute-by-minute hedging on daily RV at 0.5× versus 2× depth. The control holds the opening hedge fixed.
- H2 measures the change in that gap from the penultimate to the final hour. H1 and H2 use percentage points (pp) of RV for the relevant window.
- H3 counts scenarios in which rebalancing lowers daily RV at depth 1×. We use one-minute log returns throughout. There were no ties.

Series A reuses the 128 scenarios from the earlier H1 study. Series B uses 128 different scenarios. Each scenario shares external shocks across configurations and averages three post-warm-up days. The [original v5 test](../../../v5/results/tests.json) at 650 units used 64 scenarios, so point estimates differ. The hypotheses remain unchanged.

## Statistical verification

The [plan](PLAN.md) specifies a single Holm correction for 36 one-sided tests at 5%. All 12 H1 and 12 H2 tests have adjusted p ≤ 0.000023. All individual 95% t and bootstrap intervals lie above zero. Dropping each scenario in turn leaves all estimates positive. All 12 exact H3 tests have adjusted p = 1. The largest share of declines is 14/128 (10.94%, exact individual 95% CI 6.11% to 17.67%). We did not test differences between adjacent sizes.

[Paired data](pairs.csv) contain one row per series, size and scenario. Prefixes `thin` and `deep` denote short gamma at 0.5× and 2×. The prefix `long` denotes long gamma at 1×. Each column identifies the hedge rule and time window. In the [test results](summary.csv), `estimate` gives the mean contrast in pp for H1 and H2 or a proportion for H3. For H3, `statistic` counts declines. The bounds `ci_low` and `ci_high` are pointwise. The decision `reject` uses `p_holm`.

## Limits of the sensitivity analysis

These tests vary position size. Other assumptions can change the results more substantially.

- [Order execution](../four-market-checks/03-execution/README.md). A price limit combined with a spread reverses one-minute H1 in a separate series. A spread alone leaves the order size and H1 unchanged.
- [Strike dispersion](../four-market-checks/02-strikes/README.md). Spreading 650 units over five strikes reduces H2 by about 93%. The estimate remains positive.
- [Delta timing](../../hedge-frequency-and-rv/h3-current-auction/README.md). Switching to the current clearing price raises the number of declines under positive gamma from 5/256 to 256/256 in a separate series.
- [SPY comparison](../four-market-checks/04-empirical/README.md). These simulations cannot identify the actual effect of dealer trades on SPY.

## Reproduction

Install the [v5 dependencies](../../../v5/requirements.txt) in a Python 3.12 environment, activate it and run the following commands from the repository root.

~~~sh
python comparison/hypothesis-checks/h123-position-size/run.py
python comparison/hypothesis-checks/h123-position-size/verify.py
~~~

The [simulation](run.py) checks 1,152 baseline RV values and 640 earlier paired H1 contrasts, then saves the [checks](checks.json). The [independent verifier](verify.py) reconstructs the contrasts, confidence intervals, p-values and Holm decisions from the saved RV values without running the simulator.

Code and text prepared with the help of [OpenAI Codex](https://openai.com/codex/).
