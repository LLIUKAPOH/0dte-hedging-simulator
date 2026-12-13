# At what depth does a positive gamma stabilize the model market?

“Stabilizes” in H3 means that on the same seed, the dynamic hedge reduces the daily realized volatility relative to the frozen initial hedge. It's about the frequency of these cases. Depth D is the multiplier of the inclination of counter-demand curves, D = 1 corresponds to the base market. For a given additional order flow, its direct effect on the log price is inversely proportional to D. The numbers below are not expressed in the volume of a real order book of SPY.

| Version | First majority on the grid | First H3 support after Holm | For the first time, the negative average effect on the grid |
|---|---|---|---|
| v4 | 1.5× (34/64); 1.25× was 24/64 | 1.75× (45/64; p=0.0141); median −0.00272 pp | 2× (−0.00166 pp) |
| v5 | 4× (36/64); at 3× was 25/64 | 6× (45/64; p=0.0141); median −0.00053 pp | 6× (−0.00034 pp) |

In all subsequent checkpoints, up to 12× presumption3 It's still there. In v5, the entire initial range of 0.5–2× lies below the observed transition; it was necessary to go beyond the grid of the main study. Nana 2× decrease observed in 54 pair4 and 16 pair5. At 4× - at 64 and 36, respectively. Levels between points are not verified; there is no continuous universal threshold for these data. Both releases use the same 64 seed, which is a sensitivity analysis.

The frequency, median and median strength of the effect answer different questions. In v4 by 1.75×, the decrease occurs in 45/64 pairs, although the average change in daily RV is still weakly positive (+0.00020 pp). In v5 by 6×, the same 45/64 pairs have a negative sign, but the typical decrease is about five times smaller in modulus than in v4 at its first significant level. At great depths, the effect of rebalancing on price is small and stabilization can occur often with a small amount of effect.

## Checked out

The grid is fixed before calculating new depths: 14 levels from 0.5 to 12, both source engines, 64 seed and two hedge modes (3,584 runs, the first session in each is excluded). For all five depths of the old grid, the daily results of each mode and each seed are checked against the saved release tables with a tolerance of 1e-12 pp. With equal RV values, observation would be excluded from the sign test; there are no draws in fact. Verification is an accurate one-way binomial test against a probability of 0.5 with Holm correction for all 28 tests. The usual individual 95% binomial intervals are given in summary.csv. Neither dealer ratings nor news parameters were re-selected.

Start from the root of the repository:

~~~sh
v4/.venv/bin/python comparison/depth-and-news/h3-depth/run.py v4
v5/.venv/bin/python comparison/depth-and-news/h3-depth/run.py v5
v5/.venv/bin/python comparison/depth-and-news/h3-depth/run.py summarize
v5/.venv/bin/python comparison/depth-and-news/h3-depth/plot.py
~~~

[Protocol](PLAN.md) · [Full table and Holm correction](summary.csv) · [Paired results v4](v4_seeds.csv) · [Paired results v5](v5_seeds.csv).
