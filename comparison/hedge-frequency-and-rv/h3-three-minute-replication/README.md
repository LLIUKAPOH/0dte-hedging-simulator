# Three-minute hedging on new v5 scenarios

We test both gamma signs at 1× depth on 256 new scenarios (47000000–47000255). Rules share shocks within each scenario. Dealers either keep the opening hedge or rebalance every three minutes. All 20 dealers trade together under the synchronous rule. Under the staggered rule, groups of 6–7 trade at different offsets. Each dealer has 130 scheduled updates per session.

## Results

With three-minute hedging and five-minute sampling (3/5), both schedules reduced RV relative to the fixed hedge in all 256 positive-gamma pairs and raised it in all 256 negative-gamma pairs. This held at every one of the five offsets, after averaging offsets within each seed and under both boundary rules. The four primary tests used prespecified directions and each gave a Holm-adjusted p-value of 3.45 × 10⁻⁷⁷.

Each cell gives decreases out of 256 over the full trading day. The arrow runs from sampling at the open to averaging all offsets within each seed. The first number in a column heading is the hedge interval and the second is the RV interval in minutes. None of the 120 comparisons had ties.

| Comparison | 3/3, +γ | 3/3, −γ | 3/5, +γ | 3/5, −γ |
|---|---:|---:|---:|---:|
| Synchronous vs. fixed | 123 → 256 | 109 → 0 | 256 → 256 | 0 → 0 |
| Staggered vs. fixed | 256 → 256 | 0 → 0 | 256 → 256 | 0 → 0 |
| Staggered vs. synchronous | 256 → 236 | 0 → 145 | 173 → 218 | 106 → 86 |

For 3/3 with positive gamma, sampling from the open gave 133/256 increases under synchronous hedging (mean +0.000067 pp, all absolute changes below 0.01 pp). Offsets of one and two minutes gave 256 and 254 decreases respectively. Staggering trades also gave 256 decreases from the open. Under negative gamma, increases predominated relative to the fixed hedge. Comparing schedules directly at offset one, staggering raised RV under positive gamma and lowered it under negative gamma in all 256 pairs. Offsets zero and two gave the opposite result. These comparisons are descriptive.

## Files and reproduction

- The [plan](PLAN.md) specifies four primary tests comparing synchronous and fixed hedging with full-day five-minute RV.
- [Paired data](pairs.csv) give three-day mean RV by rule, seed, gamma sign, sampling interval, boundary convention and offset. `pooled` averages offsets within a seed. `full` retains all 390 minutes and `equal` uses the same number of complete blocks at every offset.
- [All 120 comparisons](summary.csv) report decreases, increases, ties, mean changes in pp and strict ±0.01 pp thresholds. Each contrast subtracts the second rule’s RV from the first. Adjusted p-values cover the primary family. Individual offsets reuse the same 256 scenarios.

Run from the repository root with the v5 dependencies installed.

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-three-minute-replication/run.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-three-minute-replication/summarize.py
~~~
