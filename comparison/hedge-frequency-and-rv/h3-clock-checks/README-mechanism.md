# Simultaneous and Distributed Dealers

With base depth and a positive gamma of v5, the result for hedges every five minutes and RVs in 15 minutes increments is highly dependent on whether all dealers go to one auction. RVs are higher than fixed control in all 256 comparisons. When dealers update the same positions at the same individual frequency at different minutes of the cycle, the RV is below fixed control at 255 out of 256 comparisons. The average difference varies from +0.000156 to −0.010742 pp daily RV.

## How many times out of 256 RVs have decreased

Each cell compares the corresponding variant to a fixed initial hedge at the same external shocks and at the same observation step. The numerator counts individual runs in which the average RV for three days is strictly less than the control one. No one.

| Schedule of each dealer | Enforcement | RV 1 min | RV 3 min | RV 5 min | RV 15 min |
|---|---|---:|---:|---:|---:|
| Once in 3 minutes | simultaneously | 3 | 119 | 256 | 245 |
| Once in 3 minutes | Different minutes | 38 | 256 | 256 | 255 |
| 5 minutes | simultaneously | 1 | 227 | 215 | 0 |
| 5 minutes | Different minutes | 77 | 256 | 256 | 255 |
| 15 minutes | simultaneously | 2 | 116 | 176 | 153 |
| 15 minutes | Different minutes | 103 | 256 | 256 | 256 |

When spaced, the minute RV is above the fixed control in most pairs for all three schedules. At the same time, it is below the minute RV synchronous mode in 254, 255 and 254 pairs, respectively. Two comparisons answer different questions.

## What happens inside a 15-minute block

The square of the sum of minute returns is equal to the sum of their squares plus double the sum of pairwise products. When neighboring price changes are directed in different directions, their product is negative. Therefore, an increase in the sum of minute squares may be accompanied by a fall in the sum of squares of block yields. In the table, all values represent the average paired changes in amounts in percentage units², for hedge every five minutes.

| Comparison with a fixed hedge | Minute squares | Works within blocks | Amount for blocks of 15 minutes |
|---|---:|---:|---:|
| Simultaneous transactions | +0,037233 | −0,036942 | +0,000291 |
| Separated deals | +0,001630 | −0,023059 | −0,021428 |

In the synchronous case, the two major terms are almost mutually compensated. During the separation, the contribution of minute squares drops sharply, and the sum becomes negative. Works include all the yield pairs within the block. These numbers measure change relative to control, and the output refers to the sum of squares before root extraction. The average changes in the RV itself are shown in pp in a separate CSV column.

## Design, data and reproduction

Used 20 dealers, frozen parameters v5, depth 1×, positive gamma and the same 256 seed as in the previous full table. For each seed and interval, a separate RNG stream distributes dealers in phases and selects an overall cyclical shift. The number of dealers in any two phases differs by a maximum of one. Appointment is permanent for four sessions. All dealers have the same number of scheduled updates in both modes, positions and turnover may diverge. The option changes both the simultaneity of trades and the time of updates within the day, including the last minutes before the expiry. The phases of the observation blocks are recorded from the opening. Each seed has seven market trajectories. Four RV scales are obtained from each. Depths and other methods of phase distribution require separate checks. The frequencies presented are descriptive.

- [Plan before calculating new results](PLAN-mechanism.md)
- [Changing the schedule in the engine](mechanism_market.py)
- [Script of modeling and verification](mechanism.py)
- [7,168 lines on modes, steps and seed](mechanism_raw.csv)
- [36 paired comparisons, including direct schedule comparisons](mechanism_summary.csv)

A command from the root of the project for a Python 3.12 environment with v5 dependencies

```sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-clock-checks/mechanism.py
```

The script compares all outputs elementally with the previous engine for the selected control seed. The stored RV values are exactly the same for 2,304 observations (256 seed, fixed mode and two previously verified schedules, the three previous steps). Built-in checks cover the number of updates per dealer, group uniformity, no unscheduled transactions in controls, money and stock retention, and component identity for each day and pair difference. An artificial leap with immediate return checks the sign and the multiplier two in the component of the works.
