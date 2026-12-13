# Price divergence after pausing dealer hedging

Before an auction, we copy the active market and hold dealer share positions fixed in the copy. The original market continues scheduled hedging. Both branches clear auctions under the same external shocks. For each of three measured sessions, we start windows of 1 to 16 minutes at each of the first 375 minutes. Every horizon therefore uses 375 starts × 3 days per seed. We include zero divergence before the first missed trade.

- The [plan](PLAN-freeze.md) defines the metric and averaging order.
- The [summary](freeze_summary.csv) covers 40 depths, two gamma signs, hedge intervals of 1/3/5/15 minutes and all horizons. At each endpoint we divide the price difference by the paused branch’s price and express it as a percentage. The fields `mean_abs_pct` and `mean_signed_pct` average absolute and signed differences across seeds. Positive signed values indicate a higher price with continued hedging. The bounds `abs_ci_low/high` and `signed_ci_low/high` give pointwise 95% t intervals for means across 256 seeds. The fields `abs_q025`, `median_abs_pct` and `abs_q975` describe the distribution of seed means.
- [Seed data](freeze_seeds.npz) contain two arrays, `mean_abs_pct` and `mean_signed_pct`, of shape 40 × 2 × 4 × 256 × 16. Coordinates are depth, gamma, hedge, seed and horizon. These pairs share the sample used in `h3-schedule-grid-replication`.
- In the paused branch, dealer inventories remain fixed through the endpoint. The divergence includes further trades in the active branch. The windows overlap, so intervals use independent seeds as the sampling unit.

## Results across the grid

Across all 320 combinations of depth, sign and schedule, mean absolute divergence at 16 minutes reached 99.31% to 100% of its peak over horizons 1–16. At every horizon, greater depth and longer intervals between trades reduced divergence throughout the tested grid.

At 1× with three-minute hedging and positive gamma, mean absolute divergence rose from 0.002875% after one auction to 0.003819% at minute three and peaked at 0.003822% at minute four. At minute 16 it was 0.003814% (pointwise 95% CI 0.003698% to 0.003930%). Under negative gamma the corresponding estimate was 0.003807%. With positive gamma the 16-minute estimate ranged from 0.008029% at 0.5× to 0.000306% at 12×. These estimates describe the selected 256 seeds.

## Reproduction

Run this command from the project root with the v5 dependencies and a C++17 compiler.

```sh
python comparison/dealer-hedging/h3-price-paths/freeze.py --workers 4
```

The [driver](freeze.py) retrieves prices and orders from the original grid and records warm-up returns to reconstruct chartist states. We check active one-minute RV against the archived grid for every seed and configuration. A separate calculation sets dealer orders to zero during each pause and verifies all 16 endpoints across selected depths, schedules and signs. The [kernel](freeze_kernel.cpp) compiles in a temporary directory and uses Accelerate on macOS or standard `tanh` elsewhere.

With common shocks, the return difference between branches consists of fundamentalists’ correction of the price gap, changes in chartist orders on their own path and removal of the original dealer order. EWMA volatility does not affect other agents’ orders during the pause. Prices diverge at the first missed order. Starts with the same first missed auction share a path to their respective endpoints, with a separate weight for each start. At horizon j we apply `expm1` to the cumulative log price difference. These horizons are independent of the RV sampling interval.
