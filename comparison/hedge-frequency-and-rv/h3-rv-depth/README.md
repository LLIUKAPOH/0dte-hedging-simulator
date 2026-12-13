# H3 in depth, hedge frequency and pitch RV

[Interactive tables and graphs] (Depth%20and%20hedging.html) · [360 cells](summary.csv) · [Threshold points](cutoffs.csv) · [9 paired comparisons of the ends of the grid](endpoints.csv) · [RV on all trajectories](raw.csv) · [Plan](PLAN.md).

In HTML, pages 1–2 show positive gamma, and pages 3–4 show negative gamma. The original H3 set on pages 1–2 reproduces the values and corrections of this directory. Extended table includes an interval of 3 minutes and uses [separate family of bilateral checks](../h3-signed-rv-depth/PLAN.md).

Frozen v5, positive gamma, 256 previous seedd. At each of the 40 depths, a fixed hedge and three schedules are simulated, totaling 40,960 trajectories. For each path, the daily RV is measured three times, then the three days are averaged by seed. Observations begin at the opening. Controls are recalculated for the same depth, pitch and seed. In summary.csv, a negative mean_pp indicates a lower average RV in a dynamic hedge. Wins is the number of pairs with a strictly lower RV, ties is the number of matches.

| Hedge interval | Step RV 1 min | Step RV 5 min | Step RV 15 min |
|---|---|---|---|
| 1 minute | S 5.625× | S 0.75× | S 0.75× |
| 5 minutes | No meaningful points | 0.5×x | S 3× |
| 15 minutes | No meaningful points | From 0.5× before 8× inclusively | Only 0.5× and 0.75× |

Grid points are indicated with a significant majority of RV decreases. “C” means that support is maintained up to the last 12× point. For a hedge of 15 min and a pitch of 5 min at 12 ×, the majority is still observed (154/256), but it is no longer corrected. At both intervals, 15 minutely 12× decrease observed in 140/256 steam. The frequency and magnitude of the decrease give different characteristics. For example, in a minute-by-minute hedge and an RV move 5 mine 1× before 12× frequency increased 228/256 before 256/256, (a) the average decrease has decreased with 0.01876 before 0.00272 pp

Endpoints.csv calculates the difference in effects 12× and 0.5× for each seed. A negative value indicates a shift in favor of a dynamic hedge. When measured minutely, the effect shifted downward for all 256 pairs for each schedule. In a minute-by-minute hedge and a rarer measurement, the sign of this pair shift varied: at a 5-minute RV, 121 pairs moved down, at a 15-minute one 127. The difference between averages and the number of individual decreases answer different questions.

The threshold refers to the observed grid and the selected family of 369 tests. The average intervals are individual. The work continues the already studied series. Re-used trajectories do not produce independent replication. The depth grid is scenario-based, not counted in stocks or SPY liquidity dollars.

## Reproduction

From the root of the project with Python 3.12 and v5 dependencies:

~~~sh
python comparison/hedge-frequency-and-rv/h3-rv-depth/run.py --workers 4
python comparison/hedge-frequency-and-rv/h3-rv-depth/summarize.py
python comparison/hedge-frequency-and-rv/h3-rv-depth/view.py
~~~

The simulator checks the preservation of money and shares, the schedule of transactions and the completeness of the panel. All 40,960 values of minute RV are checked against the previous experience in depth, all 3,072 values at 1× - with the previous frequency and measurement matrix. Reconciliation requires precise numerical equality.
