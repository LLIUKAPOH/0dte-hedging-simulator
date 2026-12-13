# Hedging with two signs of dealer gamma

Model v5 on Black Scholes. For positive gamma, dealers hold a call, for negative - write them out. Each sign has its own control with a fixed initial hedge. A schedule of 1, 3, 5 or 15 minutes determines the moments of trades and changes the trajectory. The RV step of 1, 3, 5 or 15 minutes determines which non-intersecting returns to measure the volatility of the same trajectory. The schedule and RV windows are tied to the opening. The depth multiplier specifies the tilt of liquidity providers’ orders. The standard position size, calibration, and execution rules remain v5.

[Open tables and charts for both gamma dealer signs](../h3-rv-depth/Depth%20and%20hedging.html). The selected depth is saved when switching between four pages. [Sensitivity checks for schedules and new scenarios](../h3-clock-checks/README.md).

## Files and results

- [Protocol](PLAN.md) fixes the design and the rule of output.
- [Summary table](summary.csv) contains 2 characters × 40 depths × 4 schedules × 4 measurement steps = 1280 cells.
- [Paired data](raw.csv) It contains 81,920 lines. The key is dealer gamma sign, depth, seed and step RV. Each RV is the average of three daily values after one heating session; the rv_frozen column gives control, the other four columns are active modes.
- In each cell, 256 pairs. wins refers to a strict decrease in RV in an active hedge, losses - increase, ties - exact equality. fraction - wins / (wins + losses). mean_pp and median_pp refer to the difference in RV active and fixed hedge in percentage points. prob_low, prob_high and ci_low, ci_high - individual 95% intervals for the share and average, respectively.
- direction = lower or higher when a majority of the mark concerned is significant after the general amendment Holm for 1280 bilateral signs tests; inconclusive means that the data for most at this level is not enough. The old enlargement applied one-sided criteria with another family of amendments. Therefore, the old RV values are reproduced accurately, and the boundaries of statistical support may vary.
- Comparisons of the difference of gamma dealer signs, comparisons of individual schedules with each other and continuous depth boundaries for these statuses are not established. The protocol measures the change in volatility within the model; these are scenario results for the same 256 seed.

## What's going on in this sample?

With positive gamma, a significant majority of decreases are observed in 393 of 640 cells, increases in 134; in 113, the direction is not established. For negative gamma, the corresponding numbers are 8, 546, and 86. These frequencies characterize the composition of the chosen grid; the depths are unevenly located. All eight cells of significant reduction with negative gamma fall on the hedge and step RV 3 minutes at a depth of 0.5× (one point), or on the hedge once every 5 minutes and RV 15 minutes at depths from 0.5× to 2× (seven points).

Primary 1×, once-in-a-lifetime 3 minutes and RVs 5 minute 256 trajectories with positive gamma showed a decrease relative to their control (average) −0.02757 pp); if gamma is negative, all 256 showed an increase (average) +0.03776 pp. When the hedge every 5 minutes and RV for 15 minutes, the directions changed, and the values were much smaller: respectively +0.000156 and −0.000161 pp. No one was exactly equal in any cell.

## Reproduction

From the root of the project, in Python 3.12 with dependencies v5/requirements.txt:

```sh
python comparison/hedge-frequency-and-rv/h3-signed-rv-depth/run.py --workers 4
python comparison/hedge-frequency-and-rv/h3-signed-rv-depth/summarize.py
python comparison/hedge-frequency-and-rv/h3-signed-rv-depth/build_view.py
python -m unittest discover -s comparison/hedge-frequency-and-rv/h3-signed-rv-depth -p 'test_signed_depth.py'
```

A second command is sufficient to re-report the saved pairs. The driver uses a proven h3-frequency simulator, a common seed list, and an h3-frequency-depth grid. Before the main simulation, checks both positions and both modes on the original 64 seed of the main v5 at its five depths. When assembled, it checks positive gamma with stored paired RV h3-rv-depth in all old cells and the coincidence of a fixed path at two signs. All calls have balance checks and no hedge flow off schedule. When reading for the summary, the keys, limb, completeness and reference to the previous pairs are checked. An independent check of the stored CSV recalculates the direction of each 1280 Cell and step-by-step Holm correction. To play with this directory, you need source releases and comparison directories on the relative paths used by the driver.
