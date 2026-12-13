# Synchronous versus staggered dealer hedging

With positive gamma at baseline depth, 15-minute RV rose relative to the fixed opening hedge in all 256 pairs when all dealers traded together every five minutes. When dealers staggered their trades but retained the same individual frequency, RV fell in 255 of 256 pairs. The mean change in daily RV shifted from +0.000156 to −0.010742 pp.

## Pairs with lower RV out of 256

Each cell counts scenarios in which mean daily RV over three days was strictly lower than with a fixed opening hedge. Both paths share external shocks and sampling times. There were no ties.

| Dealer hedge interval | Timing | RV 1 min | RV 3 min | RV 5 min | RV 15 min |
|---|---|---:|---:|---:|---:|
| 3 minutes | Synchronous | 3 | 119 | 256 | 245 |
| 3 minutes | Staggered | 38 | 256 | 256 | 255 |
| 5 minutes | Synchronous | 1 | 227 | 215 | 0 |
| 5 minutes | Staggered | 77 | 256 | 256 | 255 |
| 15 minutes | Synchronous | 2 | 116 | 176 | 153 |
| 15 minutes | Staggered | 103 | 256 | 256 | 256 |

At all three hedge intervals, staggered trading raised one-minute RV relative to a fixed hedge in most pairs. Compared with synchronous trading at the same frequency, it lowered one-minute RV in 254, 255 and 254 pairs respectively.

## What happens inside a 15-minute block

The squared block return equals the sum of squared one-minute returns plus twice the sum of all pairwise products within the block. Returns of opposite signs yield a negative product. A rise in the sum of squared one-minute returns can therefore coincide with a fall in the sum of squared block returns. The table shows mean paired changes in pp² for five-minute hedging.

| Relative to fixed hedge | Sum of squared one-minute returns | Twice the sum of cross-products | Change in sum of squared 15-minute returns |
|---|---:|---:|---:|
| Simultaneous transactions | +0.037233 | −0.036942 | +0.000291 |
| Staggered trades | +0.001630 | −0.023059 | −0.021428 |

With synchronous trading, the two terms nearly cancel. Staggering reduces the first term enough to make the total negative. This decomposition applies before taking the square root. The CSV reports mean changes in RV itself in a separate column in pp.

## Design, data and reproduction

We use 20 dealers, the frozen v5 parameters, depth 1×, positive gamma and the same 256 seeds as the earlier grid. For each seed and interval, a separate random stream assigns dealers to times within a cycle and selects a common offset. Group sizes differ by at most one and assignments stay fixed for four sessions. Each dealer has the same number of scheduled updates under both rules, but positions and turnover may differ. Staggering also changes when dealers trade near expiry. Sampling starts at the open. Each seed produces seven market paths at four RV sampling intervals. These counts are descriptive and need separate checks at other depths or with different assignments.

- [Plan before calculating new results](PLAN-mechanism.md)
- [Changing the schedule in the engine](mechanism_market.py)
- [Simulation and validation](mechanism.py)
- [7,168 observations by rule, sampling interval and seed](mechanism_raw.csv)
- [36 paired comparisons, including direct schedule comparisons](mechanism_summary.csv)

Run from the repository root with Python 3.12 and the v5 dependencies installed.

```sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-clock-checks/mechanism.py
```

For a control seed, the script compares all outputs element by element with the earlier engine. All 2,304 archived RV values matched exactly across 256 seeds, three rules and three sampling intervals. Checks cover the number of updates per dealer, group sizes, control schedules, cash and share conservation and the decomposition for each day and paired difference. A synthetic jump followed by an immediate reversal tests the sign and factor of two in the cross-products.
