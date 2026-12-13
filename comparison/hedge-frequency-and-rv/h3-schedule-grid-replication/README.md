# How a three-minute hedge compares to other v5 schedules

Independent sample from 256 scenarios (48000000–48000255), 40 depths and both gamma signs. For each pair, the regimes for the same external shocks are compared. Each dealer recalculates the hedge from opening with a period of 1, 3, 5 or 15 minutes; in control mode, the dealer holds the initial position. Within each scenario, the RV is averaged over the three sessions following the day of warm-up. Both observation grids cover the entire session.

## The result

The three-minute hedge outperformed all three alternatives only with a positive gamma. For the five-minute RV from the opening, this happened at depths of 0.5×, 0.75× and 1×. When averaging phases, a depth of 1.25× was added, and for a three-minute RV, a winning point of 0.5× appeared. In each of these combinations, the three-minute mode yielded a lower average RV relative to the fixed hedge. With a negative gamma, it did not bypass all three alternatives at any time.

Primary 1×, positive gamma and five-minute RV from opening hedge times 3 minutes off schedules 1, 5 and 15 minutely 171, 256 and 256 pairs, respectively. Average benefits are 0.00829, 0.02804 and 0.02806 pp. After phase averaging, 193, 254 and 256 wins, average benefits 0.00788, 0.00777 and 0.02478 pp All over the grid in 1732 of 1920 Direct comparisons absolute average difference is less 0.01 pp The average advantage of the three-minute mode over each of the three alternatives exceeded 0.01 pp for the five-minute RV at depths of 0.5× and 0.75× for both measurement methods, and for the three-minute RV at depth of 0.5× for phase averaging (everywhere positive gamma).

The solution after phase averaging changed in 79 out of 320 combinations. Of the 320 solutions from the opening, 3 give the advantage of three minutes, 237 - at least one alternative, 80 remain open. After phase averaging, the corresponding numbers are 5, 233 and 82. These shares belong to the composition of the studied grid. In an independent audit 4×4 from the opening, the sign of the average effect relative to the fixed hedge coincided with the previous table 1266 of 1280 Cells.

## How to read the results

[Tables by depth](DEPTHS.md) It shows where 3 minutes bypassed all three schedules, which alternatives yielded less RV, and where data for a solution is scarce. A significant majority is determined by the signs of the pair difference, so next to the number of victories it is worth reading its average size.

- [Plan](PLAN.md) The new sample, 1920 basic direct tests, and the selection rule are recorded. For 2560 For comparisons with fixed hedges, a separate Holm correction applies.
- [Paired data](pairs.csv) It contains five RVs for each combination of depth, gamma, seed, step, and measurement hours. In open lines, observations are counted from the opening, in pooled, all allowable biases are averaged within one seed on the same price path.
- [Direct comparisons](direct.csv) Frequency and magnitude of the difference: RV in a hedge every 3 minutes minus RV in an alternative schedule. The lower_001 and higher_001 columns are considered, respectively, the differences strictly below −0.01 and above +0.01 pp of the daily RV. The average may be small, even with a steady majority.
- [The solution for each combination](winners.csv) This indicates all intervals that have bypassed 3 minutes and the average effect of a three-minute hedge versus a fixed one. [Complete Matrix vs Fixed Control](summary.csv) serves as a source for [HTML in depth](../h3-rv-depth/Depth%20and%20hedging.html).

## Reproduction

From the root of the project in Python 3.12 environment with v5 dependencies

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/run.py --workers 4
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/summarize.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/depth_ranges.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-signed-rv-depth/build_view.py
~~~

If the paired data is already saved, the last three commands are enough to reassemble summary and HTML.
