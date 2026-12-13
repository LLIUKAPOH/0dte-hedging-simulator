# At what depth does positive gamma stabilize the simulated market?

For H3, a pair counts as a stabilization when daily realized volatility is lower under rebalancing than under a fixed opening hedge on the same seed. Depth D scales the slope of aggregate counterparty demand. At D = 1 the market has baseline depth. The direct log price impact of a given order varies inversely with D. These multipliers have no direct conversion to SPY order book volume.

| Version | First majority on the grid | First H3 support after Holm | First negative mean effect |
|---|---|---|---|
| v4 | 1.5× (34/64); 1.25× was 24/64 | 1.75× (45/64; p=0.0141); median −0.00272 pp | 2× (−0.00166 pp) |
| v5 | 4× (36/64); at 3× was 25/64 | 6× (45/64; p=0.0141); median −0.00053 pp | 6× (−0.00034 pp) |

Once significant, H3 retains support at every subsequent tested depth through 12×. The v5 transition lies beyond the original 0.5–2× range. At 2× we observed 54 decreases in v4 and 16 in v5. At 4× the counts were 64 and 36. Untested intermediate levels remain unknown. Both releases use the same 64 seeds in this sensitivity analysis.

Frequency, median and mean measure different aspects of stabilization. At 1.75× in v4, RV fell in 45/64 pairs despite a positive mean change of +0.00020 pp. At 6× in v5, 45/64 pairs also showed declines, but the median decline was roughly one fifth as large. Rebalancing can lower RV frequently while having little impact on prices in deep markets.

## Design and checks

Before evaluating new depths we specified 14 levels from 0.5× to 12×, two engines, 64 seeds and two hedging rules. We discarded the first session of each of 3,584 runs. At the five original depths, daily outcomes matched the release tables for each seed and rule within 1e−12 pp. The exact one-sided binomial test compares the probability of a decline with 0.5 and excludes ties. There were no ties. Holm correction covers 28 tests. The file `summary.csv` gives pointwise 95% binomial intervals. Dealer positions and news parameters remained fixed.

Run the following commands from the repository root.

~~~sh
v4/.venv/bin/python comparison/depth-and-news/h3-depth/run.py v4
v5/.venv/bin/python comparison/depth-and-news/h3-depth/run.py v5
v5/.venv/bin/python comparison/depth-and-news/h3-depth/run.py summarize
v5/.venv/bin/python comparison/depth-and-news/h3-depth/plot.py
~~~

[Protocol](PLAN.md) · [Full table and Holm correction](summary.csv) · [Paired results v4](v4_seeds.csv) · [Paired results v5](v5_seeds.csv).
