# Market depths with a majority of RV declines

With minute-by-minute hedging and one-minute sampling, results are inconclusive from 3× to 4.25×. At 4.375×, the next tested depth, RV fell in 298 of 512 pairs (simultaneous interval 50.6–65.6%). The mean decline was only 0.00018 pp. No decline exceeded 0.01 pp.

| Hedge / RV interval | Majority of increases | Inconclusive | Majority of declines |
|---|---|---|---|
| 1/1 min | 0.5–2.5× (9 depths) | 3–4.25× (11 depths) | 4.375–12× (20 depths) |
| 3/5 min | — | — | 0.5-12× (40 depths) |

Ranges include only the tested, unevenly spaced depths. All comparisons use long gamma and a fixed-hedge control. With three-minute hedging and five-minute RV, all 512 pairs at every depth showed declines. The simultaneous exact lower bound is 98.44%. At 1× the mean decline was 0.02742 pp, with 511 declines above 0.01 pp. At 12× the mean decline was 0.00264 pp and none exceeded the threshold.

## Where does the uncertainty range come from?

We pool two disjoint cohorts of 256 seeds beginning at 45 million and 48 million under identical v5 rules and sampling. This retrospective analysis selected both curves before computing the bands. Days and offsets are averaged within each scenario. We count strict declines at each tested depth. There were no ties.

The primary bands use two-sided Clopper–Pearson intervals with Bonferroni correction over 2 × 40 probabilities. Independent seeds ensure at least 95% familywise coverage despite dependence across depths. A sensitivity check uses the 95th percentile of the maximum absolute deviation across 80 points in 20,000 bootstrap samples. Resampling preserves cohort sizes and keeps each seed’s depths and curves together. We clip bands to [0, 1] and require them to lie strictly above or below 1/2 to classify a majority.

For one-minute hedging and sampling, the less conservative bootstrap band also identifies majority increases at 3× and 3.125× and majority declines at 4.125× and 4.25×. The boundary depends on the method. Separate cohort bands first show a clear majority of declines at 5.625× and 4.25× respectively. Each diagnostic band covers its own family. These results describe model probabilities and cannot estimate SPY depth.

## Reproduction

Run `v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/05-depth-bands/run.py` from the repository root. The script reads both archived panels and reports, checks counts of declines, increases and ties and mean changes across 160 cohort cells, and verifies exact interval bounds by inverting the binomial test.

- [Separate and pooled cohorts by depth](bands.csv). Bounds are proportions and RV changes are in pp.
- [Adjacent ranges on the grid](ranges.csv).
- [Paired panel](paired.npz). The array `delta_rv_pp[seed, curve, depth]` subtracts fixed RV from dynamic RV. The archive includes `seed`, `hedge`, `rv` and `depth` labels.
- [Code](run.py) and [source checks](audit.json).

![Proportion of decreases and magnitude of change by depth](depth-bands.png)

The upper panel shows exact simultaneous intervals for the percentage of declines. The gray band below spans mean RV changes from −0.01 to +0.01 pp. Run [plot.py](plot.py) in the same environment to regenerate the figure.
