# Price after temporary stop of hedge

Before the auction, we make a copy of the current active market and fix the number of dealer shares in the copy. The prices of both branches continue to add up at auctions with the same external shocks. Compare it to the market where the dealer continued his schedule. Windows 1 to 16 minutes long start in each of the first 375 minutes of each of the three sessions measured. For each horizon, the denominator is the same: 375 starts × 3 days per seed. Zero divergence to the nearest trade is in the average.

- [Plan](PLAN-freeze.md) It sets the metric and the order of averaging.
- [Table](freeze_summary.csv) It shows results on 40 depths, two gamma signs, schedules of 1/3/5/15 minutes and each horizon. mean_abs_pct is the seed average of the absolute percentage divergence. mean_signed_pct is the average of the landmark difference, where a positive number means a higher price in a continuing hedged market. Both values are rationed to the final price of the branch with a stop. The intervals abs_ci_low/high and signed_ci_low/high are individual 95% t-intervals of the mean of 256 seed; abs_q025, median_abs_pct, abs_q975 characterize the range of average scenarios. The unit of these indicators is the percentage of the price.
- [Data from seed](freeze_seeds.npz) There are two numerical matrices: mean_abs_pct and mean_signed_pct, 40 × 2 × 4 × 256 × 16. The eponymous coordinates of depth, gamma, hedge, seed, horizon set values along the axes. The pairs belong to the same sample as the h3-schedule-grid-replication.
- The dealer's position in the stop branch remains constant until the end of the window. While the branch is frozen, the difference also reflects transactions that continue in the active branch. Different windows overlap; intervals for averages are calculated by independent seed rather than windows.

## Result on the selected grid

On the 16-minute horizon, the average absolute divergence was between 99.31% and 100% of its maximum curve over horizons 1–16 across all 320 depth, sign and schedule combinations. For each horizon, increasing depth and increasing the interval between trades reduced the discrepancy across all verified points.

At a depth of 1× and a three-minute hedge, the average absolute divergence for positive gamma rose from 0.002875% after the first auction to 0.003819% in the third minute; a maximum of 0.003822% was observed in the fourth. At the sixteenth minute, it was 0.003814% with an individual 95% average interval from 0.003698 to 0.003930%. With a negative gamma, the corresponding score in the sixteenth minute is 0.003807%. With a positive gamma and the same schedule, the sixteen-minute value varies from 0.008029% by 0.5× to 0.000306% by 12×. These are the characteristics of the model on the selected 256 seed.

## Reproduction

From the root, with Python and v5 dependencies, as well as the C++17 compiler:

```sh
python comparison/dealer-hedging/h3-price-paths/freeze.py --workers 4
```

[Driver](freeze.py) Receives prices and actual orders of the original simulator with the previous grid and records the returns of the warming day to restore the states of trend traders. Active minute RVs are checked against the stored grid for all combinations and seed. On an independent account, according to the original auction equations, dealer orders are zeroed in the control windows. All 16 endpoints for different depths, schedules and signs are checked. Sources [nucleus](freeze_kernel.cpp) Compiled to a temporary directory; macOS uses the system Accelerate, on other platforms the standard tanh.

For a clone, it is enough to calculate deviations from the original full run. In case of general external shocks, the change in the next yield is equal to the sum of three components: correction of the price gap by fundamentalists, change in the orders of trend traders on their own path, and withdrawal of the actual dealers’ order. The EWMA does not affect the applications of the remaining participants during the pause. The branch diverges from the original market for the first time at the time of the missed bid. All starts between two scheduled auctions with the same first pass share one trajectory to the corresponding endpoint, keeping a separate weight of each start. The price discrepancy on the horizon j is calculated using expm1 from the accumulated log-price difference. Duration and time of price measurement are not included in the RV step.
