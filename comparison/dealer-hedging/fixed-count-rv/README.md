# How the number of call buyers changes the hedging effect

[Interactive table in Russian](../../../output/H3-depth.html) · [Design](PLAN.md) · [Dealer assignments](positions.csv) · [Paired observations](pairs.csv.gz) · [Summary](summary.csv)

The third tab fixes the number of buyers among 20 dealers. Each seed determines which dealers buy. Position weights differ, so equal numbers of buyers and sellers can still produce net exposure. The [probability experiment](../mixed-dealer-gamma/) on page 43 of the full report allows the number of buyers to vary.

The first two tabs use [2,560 cells](../../hedge-frequency-and-rv/h3-schedule-grid-replication/summary.csv) from the single-sign experiment at 40 depths. The third tab reports 1,920 descriptive comparisons across four depths, five buyer counts, three windows, four hedge schedules, four RV sampling intervals and two offset rules. The tabs reuse the same 256 scenarios. The [baseline H3 decision](../../../v5/results/tests.json) uses a separate set of 64 paired scenarios.

## Reading the results

At 1× depth, rebalance every three minutes, measure the full day and average over offsets. With 15 buyers and five sellers, the mean RV change is +0.00498 percentage points using one-minute returns and −0.01525 using five-minute returns. With ten buyers and ten sellers, five-minute RV falls in 127 pairs, rises in 124 and ties in five.

Each row of the paired archive contains one seed, depth, buyer count, window, sampling interval and offset rule. The 122,880 rows each contain five RV values. Column `rv_0` holds the control. Subtract it from `rv_1`, `rv_3`, `rv_5` or `rv_15` to obtain a paired effect in percentage points. Counts use a tie tolerance of 1e−12 percentage points. Each comparison uses 256 independent seeds.

## Reproduction

From the repository root, activate the v5 environment. These checks read the saved data without changing them.

```sh
python comparison/dealer-hedging/fixed-count-rv/calculate.py --check
python comparison/dealer-hedging/fixed-count-rv/build.py --check
```

The first command checks 1,280 dealer assignments, recomputes all 1,920 summaries and compares 81,920 daily RV values against the single-sign archive. The second reconstructs the entire standalone HTML file and checks it byte for byte.

To rerun the simulations and rebuild the table, run the following commands in a clean copy. They replace the three result files in this directory and `output/H3-depth.html`.

```sh
python comparison/dealer-hedging/fixed-count-rv/calculate.py
python comparison/dealer-hedging/fixed-count-rv/build.py
```

The simulation uses the v5 market engine through the [mixed-position implementation](../mixed-dealer-gamma/run.py). The HTML template contains the Russian interface shared by both PDFs.
