# Current delta when changing frequency and starting trading

Depth 1×, base v5, 256 previously used scenarios from auction ambiguity check. Dealers submit a conditional application, and the auction price and hedge volume are determined jointly. If a short gamma allows several prices, choose the nearest to the previous mark. The hedge period is given in minutes. For each overall shift, we launch a separate market from the start of the warm-up. Results are averaged by shifts separately within each scenario. In a spaced schedule, groups come out at different minutes of the same cycle. Groups are determined, checked one layout of dealers in groups.

The tables show the average change in daily RV to pp relative to the fixed hedge and the number of decreases out of 256 after averaging the overall shifts. The step of measurement in the column headings.

## Long position

| hedge | RV1 | RV3 | RV5 | RV15 |
|---|---|---|---|---|
| 1 | -0.10315 · 256 | -0.04995 · 256 | -0.03082 · 256 | -0.01030 · 256 |
| 3 | -0.02146 · 256 | -0.03882 · 256 | -0.02702 · 256 | -0.01001 · 256 |
| 5 | -0.00703 · 243 | -0.01922 · 256 | -0.02423 · 256 | -0.00984 · 256 |
| 15 | +0.00674 · 6 | -0.00225 · 232 | -0.00499 · 256 | -0.00827 · 256 |

## Short position

| hedge | RV1 | RV3 | RV5 | RV15 |
|---|---|---|---|---|
| 1 | +0.18131 · 0 | +0.06997 · 0 | +0.04474 · 0 | +0.02045 · 0 |
| 3 | +0.10330 · 0 | +0.08655 · 0 | +0.05007 · 0 | +0.01982 · 0 |
| 5 | +0.08003 · 0 | +0.05896 · 0 | +0.05250 · 0 | +0.01802 · 0 |
| 15 | +0.05202 · 0 | +0.02975 · 0 | +0.02305 · 0 | +0.01684 · 0 |

At the long position for hedge 3 min/RV5, the decrease in relative to fixed was maintained in 256/256 scenarios on each overall shift and when group separations occurred. In a 15-minute hedge, the minute RV averaged 0.00674 pp for overall shifts, and in group trading at different minutes it dropped 0.00836 pp. Both effects are modulus smaller than the operating threshold of 0.01 pp. With a short position and the same two schedules, the sign remained positive.

Twelve straight comparisons of synchronous intervals 3/5/15 versus minute-by-minute hedge (two digits × RV1/5) are significant after Holm correction at 5%. Directions on a five-minute RV for a short gamma vary in intervals. The intervals in the tables are individual 95% according to independent scenarios. Frequencies by shifts characterize the associated measurements of one scenario.

[Plan](PLAN.md) · [Code](run.py) · [Couples](pairs.csv.gz) · [All comparisons with fixed and past delta](summary.csv) · [Direct comparisons with frequency of 1 min](direct.csv) · [Bridging](audit.json). In the phase field, the number means a general shift from the opening, pooled means averaging the overall shifts, spread means the separation of dealers. From the root of the project run .venv/bin/python comparison/hedge-frequency-and-rv/h3-current-schedule-phases/run.py.
