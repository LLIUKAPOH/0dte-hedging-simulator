# Current-price delta by hedge interval and starting offset

At 1× depth, we use baseline v5 and the same 256 scenarios as the auction ambiguity study. Dealers submit conditional orders. The auction jointly determines prices and hedge volumes. If short gamma admits multiple clearing prices, we choose the one closest to the previous price. Each common trading offset starts a separate simulation from burn-in. We average across offsets within each scenario. The staggered schedule uses one deterministic assignment of dealers to different minutes of the cycle.

Each cell gives the mean change in daily RV in pp relative to a fixed opening hedge and the number of decreases out of 256 after averaging across common offsets. Rows give hedge intervals and columns give RV sampling intervals in minutes.

## Long calls

| hedge | RV1 | RV3 | RV5 | RV15 |
|---|---|---|---|---|
| 1 | -0.10315 · 256 | -0.04995 · 256 | -0.03082 · 256 | -0.01030 · 256 |
| 3 | -0.02146 · 256 | -0.03882 · 256 | -0.02702 · 256 | -0.01001 · 256 |
| 5 | -0.00703 · 243 | -0.01922 · 256 | -0.02423 · 256 | -0.00984 · 256 |
| 15 | +0.00674 · 6 | -0.00225 · 232 | -0.00499 · 256 | -0.00827 · 256 |

## Short calls

| hedge | RV1 | RV3 | RV5 | RV15 |
|---|---|---|---|---|
| 1 | +0.18131 · 0 | +0.06997 · 0 | +0.04474 · 0 | +0.02045 · 0 |
| 3 | +0.10330 · 0 | +0.08655 · 0 | +0.05007 · 0 | +0.01982 · 0 |
| 5 | +0.08003 · 0 | +0.05896 · 0 | +0.05250 · 0 | +0.01802 · 0 |
| 15 | +0.05202 · 0 | +0.02975 · 0 | +0.02305 · 0 | +0.01684 · 0 |

With long calls, three-minute hedging and five-minute sampling, RV fell in 256/256 pairs at every common offset and with staggered orders. For 15-minute hedging, one-minute RV rose by 0.00674 pp on average across common offsets and fell by 0.00836 pp with staggered orders. Both magnitudes are below 0.01 pp. With short calls both schedules raised one-minute RV.

All 12 direct comparisons of synchronous 3-, 5- and 15-minute hedging against one-minute hedging were significant after Holm correction at 5% across two gamma signs and two RV sampling intervals (1 and 5 minutes). For short gamma, the direction at five-minute sampling varied by hedge interval. The individual 95% intervals use independent scenarios. Offsets within each scenario are dependent.

[Plan](PLAN.md) · [Code](run.py) · [Paired paths](pairs.csv.gz) · [Comparisons with the fixed hedge and previous-price delta](summary.csv) · [Comparisons with one-minute hedging](direct.csv) · [Audit](audit.json). A numeric phase gives the common offset from the open, `pooled` averages common offsets and `spread` staggers dealers. From the repository root run `v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-current-schedule-phases/run.py`.
