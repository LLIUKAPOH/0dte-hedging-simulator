# Reproducibility of three-minute wins after phase averaging

Four of the five wins of the three-minute hedge found in the new sample were repeated on the previous one. In all four cases, dealers have positive gamma, RV is measured at five-minute returns, and depths are 0.5×, 0.75×, 1× and 1.25×. With a negative gamma in no sample, the three-minute mode did not simultaneously bypass all three alternatives in phase-averaged RV.

Each sample has 256 scenarios. By victory we mean the significant majority of pairs with a decrease in RV with a direct comparison of the interval of 3 minutes with each of the intervals of 1, 5 and 15 minutes. In this test, we apply the Holm correction separately for each sample to 1920 comparisons covering both frames. "The other" means that at least one alternative significantly bypassed the three-minute hedge. "Open" means that there was not enough data to select. Columns below 45 million and 48 million indicate the beginning of the seed range of the corresponding sample.

## Five known victories and one additional in the previous sample

In all rows of the table, gamma is positive. This is a direct comparison to the minute-by-minute hedge. It determined the discrepancy between the results at the two border points. The number of decreases from 256 and the average difference of "three-minute minus every minute" in pp daily RV were recorded. In each of the six rows of hedges, 3 minutes significantly bypassed the intervals 5 and 15 minutes in both samples.

| Depth | Step RV | 45 million, decline and average | 48 million, decline and average | Victory over all |
|---:|---:|---|---|---|
| 0,5× | 5 minutes | 236, −0,05831 | 242, −0,05797 | Both samples |
| 0,75× | 5 minutes | 214, −0,01981 | 219, −0,01899 | Both samples |
| 1× | 5 minutes | 198, −0,00891 | 193, −0,00788 | Both samples |
| 1,25× | 5 minutes | 177, −0,00392 | 176, −0,00343 | Both samples |
| 0,5× | 3 minutes | 152, −0,04927 | 163, −0,04671 | Only 48 million |
| 1,5× | 5 minutes | 167, −0,00209 | 159, −0,00158 | Only 45 million |

At 1.25× and a 5-minute RV step, the transition from opening to phase averaging gave victory in both samples. In comparison with the minute-by-minute hedge, the adjusted p is 0.00000075 and 0.00000155, respectively. The average advantage over him is less than 0.01 pp in both.

The second added victory in the 0.5× The three-minute RV is sensitive to the composition of scenarios. The average decrease versus minute is greater than 0.04 pp in both samples, but Holm-adjusted p for most is 1 at 152/256 decreases and 0.00823 at 163/256 decreases. At 1.5× with a five-minute RV, the first sample was distinguished by a smaller Holm-adjusted p (0.000910 vs. 0.07045). In both cases, the direction of the observed majority and the middle remained.

Average decline relative **each** alternatively exceeded 0.01 pp in both samples when measuring RV every 5 minutes at 0.5× and 0.75×, and every 3 minutes at 0.5×. Simultaneously, the size condition and the statistical criterion in all three comparisons in both samples were met on the first two combinations. 0.01 pp is the descriptive threshold of the project.

## All 320 Phase Averaging Results

| 45 million ↓ / 48 million | 3 minutes bypassed everyone | Other | Open | Totally |
|---|---:|---:|---:|---:|
| 3 minutes bypassed everyone | 4 | 0 | 1 | 5 |
| Other | 0 | 190 | 0 | 190 |
| Open | 1 | 43 | 81 | 125 |
| Totally | 5 | 233 | 82 | 320 |

275 of the 320 tripartite decisions were matched. In 43 combinations, the previous sample left the selection open, and the new one revealed the best alternative schedule. These are all 40 depths with negative gamma and minute RV (advantage at the interval of 15 minutes), as well as three depths with positive gamma and minute RV (advantage at the interval of 1 minute). There is only one phase for a minute RV, so these 43 discrepancies are associated with a sample of scenarios. Conclusions for neighboring depths are dependent, as they are given the same external shocks. In 960 direct comparisons, after phase averaging, there was no change in the statistically significant majority to a significant majority in the opposite direction.

From the discovery of families in 1920 coincided 273/320 results. In [separate inspection only from the opening](../../hypothesis-checks/h3-rv-report-check/README.md) It was 255/320 when corrected for 960 tests. The inclusion of the second grid in the family changes the adjusted p and the final categories.

## Data, protocol and reproduction

- [Plan](PLAN.md) The results are already known prior to the analysis.
- [Paired values of the previous sample, compressed CSV](data/pairs_45m.csv.gz) and [source](../h3-schedule-grid-replication/pairs.csv) It contains 163,840 lines and five RVs per line. All schedule comparisons are paired inside the seed, after the first day of warming up for three full sessions.
- [Previous sample, direct comparisons](results/direct_45m.csv), [Comparison with fixed hedge](results/summary_45m.csv) and [schedule-decision](results/winners_45m.csv) They include both ways of counting. Family from 2560 Fixed-mode comparisons are processed separately.
- [Comparison of 320 final decisions](results/pooled_decisions.csv) and [960 pairs of direct comparisons between samples](results/pooled_direct.csv) They show drop numbers, Holm-adjusted p, average differences and their individual 95% intervals, as well as the number of changes greater than 0.01 pp in both directions. The identifiers of the two samples are used separately.
- [Modelling](run.py) Calls the original engine and the previous open/pooled measurement. [Processing](compare.py) Reapply the original algorithm to both samples. [Independent reconciliation](verify.py) Reduces counters, average, accurate bilateral p, Holm correction, and solutions directly from paired CSVs using binomial coefficients.

Root commands in Python 3.12 with v5 dependencies

```sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-phase-cohort-check/run.py --workers 3
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-phase-cohort-check/compare.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-phase-cohort-check/verify.py
```

All 409,600 RV values for individual seed and modes are checked with the previous files from the opening. Maximum discrepancy 6.66×10⁻¹⁶ pp With a phase panel at 1× and a positive gamma, all 10,240 values for the two reference methods matched; with a negative gamma, all six available test lines for the average and number of decreases matched. In the new sample, all 1920 straight, 2560 control and 640 final lines with source summaries were checked. Separately checked 3840 direct tests and 1280 two-sample solutions. Each cell has a complete set of 256 unique seed.
