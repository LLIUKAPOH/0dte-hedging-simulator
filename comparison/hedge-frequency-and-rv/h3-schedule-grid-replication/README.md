# How a three-minute hedge compares to other v5 schedules

This independent cohort contains 256 scenarios (48000000–48000255) at 40 depths under both gamma signs. We compare rules under identical shocks. Dealers rebalance every 1, 3, 5 or 15 minutes from the open or hold the opening hedge fixed. We average RV over three sessions after one warm-up day within each scenario. Both sampling conventions cover the full session.

## Results

Three-minute hedging beat all three alternatives only under positive gamma. With five-minute sampling from the open this occurred at 0.5×, 0.75× and 1×. Averaging offsets added 1.25× for five-minute RV and 0.5× for three-minute RV. In each case it also lowered mean RV relative to a fixed hedge.

At 1× with positive gamma and five-minute RV from the open, three-minute hedging beat 1-, 5- and 15-minute schedules in 171, 256 and 256 pairs, with mean advantages of 0.00829, 0.02804 and 0.02806 pp respectively. After averaging offsets the counts were 193, 254 and 256 and the means were 0.00788, 0.00777 and 0.02478 pp. The absolute mean difference was below 0.01 pp in 1,732 of 1,920 direct comparisons. Three-minute hedging beat every alternative by more than 0.01 pp on average with positive gamma and five-minute RV at 0.5× and 0.75× under both conventions, and with positive gamma and three-minute RV at 0.5× after averaging offsets.

Averaging offsets changed 79 of 320 classifications. Sampling from the open favored three-minute hedging in 3 cases, at least one alternative in 237 and neither in 80. Averaging offsets gave 5, 233 and 82 respectively. These counts depend on the grid. In the independent 4×4 check using returns from the open, the sign of the mean difference versus the fixed hedge matched the earlier grid in 1,266 of 1,280 cells.

## How to read the results

[Tables by depth](DEPTHS.md) show where three-minute hedging outperformed every alternative, where another schedule lowered RV and where comparisons were inconclusive. Sign tests count the direction of paired differences. Also consider their mean size.

- The [plan](PLAN.md) specifies the new cohort, the 1,920 direct tests and the classification rule. A separate Holm correction covers 2,560 comparisons with a fixed hedge.
- [Paired data](pairs.csv) give five RVs per depth, gamma sign, seed, interval and sampling convention. `open` starts at the opening auction. `pooled` averages all offsets within one seed on the same path.
- [Direct comparisons](direct.csv) subtract the alternative schedule’s RV from three-minute hedging RV. `lower_001` and `higher_001` count differences strictly below −0.01 and above +0.01 pp respectively. A large majority can coexist with a small mean difference.
- [Classifications](winners.csv) list schedules that outperformed three-minute hedging and its mean effect versus a fixed hedge. The [full fixed-hedge grid](summary.csv) supplies the [depth explorer](../h3-rv-depth/Depth%20and%20hedging.html).

## Reproduction

Run from the repository root with Python 3.12 and the v5 dependencies.

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/run.py --workers 4
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/summarize.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/depth_ranges.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-signed-rv-depth/build_view.py
~~~

With the paired data already saved, run only the last three commands to rebuild the summaries and HTML.
