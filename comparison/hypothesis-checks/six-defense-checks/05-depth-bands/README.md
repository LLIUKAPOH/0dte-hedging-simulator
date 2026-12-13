# At what proven depths most scenarios have reduced RV

For a basic minute H3 with a minute-by-minute hedge, the uncertainty area covers nodes from 3× to 4.25×. At the first depth tested above this area, 4.375×, 298 of the 512 scenarios were reduced. The combined interval for the share is 50.6-65.6%. At the same time, the average economic value of the decline is only 0.00018 pp, and in none of the 512 pairs the decrease does not exceed 0.01 pp.

| Synchronous hedge/RV measurement | Most of them have risen | Majority direction undetermined | Most of them got a drop |
|---|---|---|---|
| 1/1 min | 0.5–2.5× (9 knots) | 3–4.25× (11 knots) | 4.375–12× (20 knots) |
| 3/5 min | — | — | 0.5-12× (40 knots) |

Hereinafter, the ranges refer only to the nodes of the former uneven grid. Comparison is always with a fixed hedge with a positive gamma. For 3/5, all 512 pairs at each depth yielded a decrease; the simultaneous exact lower bound of the share is 98.44%. Nana 1× decline 0.02742 pp, in 511 pairing 0.01 pp Nana 12× decline 0.00264 pp, there is no excess of the working threshold.

## Where does the uncertainty range come from?

Two existing non-intersecting archives of 256 seed, 45 and 48 million are combined. Rules v5 and measurements are common. The analysis is retrospective, the choice of two curves is fixed before calculating the bands. Days and phases are already averaged within scenarios. In each node, we count the share of strict decreases; no one in these two curves.

The main conclusion uses bilateral intervals of Klopper-Pearson with Bonferroni on 2 × 40 probabilities. Family coverage is not lower than 95% with independent seed, regardless of the relationship between the depths of the same path. The test strip is the 95th percentile of the highest absolute deviation of the score on 80 nodes in 20,000 bootstrap samples. One selected seed carries both curves and all depths at once; the numbers from each cohort are fixed. Limit the band to the interval [0;1]. The resulting “growth/decrease in the majority” equivalents use strict limits of 1/2.

A less conservative bootstrap strip calls 3 and 3.125× the area of growth and 4.125 and 4.25× drop-off 1/1. Therefore, narrow differences at the edge should be read along with the chosen method. For individual cohorts, the strong majority of declines for 1/1 start at 5.625× and 4.25×, respectively. The resulting boundaries refer to the probability of the simulator parameters. None of these procedures assess the depth of the SPY. Stripes for individual cohorts are diagnostic, each covering its own family.

## Reproduction

From the root of the project `.venv/bin/python comparison/hypothesis-checks/six-defense-checks/05-depth-bands/run.py`. You need two source panels and the corresponding previous reports, the paths are specified in the code. For 160 cells of individual cohorts, the number of decreases, elevations, draws and averages against previous reports was checked. The boundaries of the exact intervals are further verified through the inversion of the binomial test.

- [All nodes, both cohorts and unification](bands.csv). Confidence boundaries are written in shares, changes in RV to pp
- [Adjacent areas on the verified grid](ranges.csv).
- [Pair panel](paired.npz). `delta_rv_pp[seed, curve, depth]`axes `seed`, `hedge`, `rv`, `depth` They're kept inside. The sign is the active minus fixed.
- [Code](run.py) and [source-file control](audit.json).

![Proportion of decreases and magnitude of change by depth](depth-bands.png)

At the top are the exact simultaneous intervals for the percentage of decreases. At the bottom, the gray stripe indicates changes in the average RV from −0.01 before +0.01 pp For redrawing, perform [plot.py](plot.py) in the same environment.
