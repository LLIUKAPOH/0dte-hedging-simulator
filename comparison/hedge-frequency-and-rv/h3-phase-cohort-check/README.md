# Does the advantage of three-minute hedging replicate across cohorts?

Four of the five combinations favoring three-minute hedging in the newer cohort also favored it in the earlier one. All four used positive gamma and five-minute RV at 0.5×, 0.75×, 1× and 1.25×. With negative gamma, three-minute hedging never beat all three alternatives after averaging RV over offsets in either cohort.

Each cohort contains 256 scenarios. We favor three-minute hedging when it lowers RV in a significant majority of pairs against each of the 1-, 5- and 15-minute schedules. Holm correction covers 1,920 comparisons across both sampling conventions within each cohort. “Other” means at least one alternative significantly outperformed three-minute hedging. “Open” means inconclusive. The labels 45 million and 48 million give each cohort’s first seed.

## Five cases from the newer cohort and one additional earlier case

All six rows use positive gamma. Each shows the number of decreases out of 256 and the mean daily RV difference in pp for three-minute minus one-minute hedging. This comparison determined the two differences in classification between cohorts. Three-minute hedging significantly outperformed five- and 15-minute hedging in all six rows in both cohorts.

| Depth | RV interval | 45 million, count and mean | 48 million, count and mean | Three minutes beats all alternatives |
|---:|---:|---|---|---|
| 0.5× | 5 minutes | 236, −0.05831 | 242, −0.05797 | Both samples |
| 0.75× | 5 minutes | 214, −0.01981 | 219, −0.01899 | Both samples |
| 1× | 5 minutes | 198, −0.00891 | 193, −0.00788 | Both samples |
| 1.25× | 5 minutes | 177, −0.00392 | 176, −0.00343 | Both samples |
| 0.5× | 3 minutes | 152, −0.04927 | 163, −0.04671 | Only 48 million |
| 1.5× | 5 minutes | 167, −0.00209 | 159, −0.00158 | Only 45 million |

At 1.25× with five-minute RV, averaging offsets instead of sampling only from the open favored three-minute hedging in both cohorts. Against one-minute hedging, adjusted p-values were 0.00000075 and 0.00000155 respectively. The mean advantage was below 0.01 pp in both.

At 0.5× with three-minute RV, the mean reduction against one-minute hedging exceeded 0.04 pp in both cohorts. Still, the Holm-adjusted p-values were 1 for 152/256 reductions and 0.00823 for 163/256. At 1.5× with five-minute RV, the earlier cohort had the smaller adjusted p-value (0.000910 versus 0.07045). In both cases the observed majority and the mean retained their directions.

The mean reduction against **each** alternative exceeded the descriptive threshold of 0.01 pp in both cohorts with five-minute RV at 0.5× and 0.75× and with three-minute RV at 0.5×. Only the first two combinations also met the statistical criterion in all three comparisons in both cohorts.

## All 320 classifications after averaging offsets

| 45 million ↓ / 48 million | 3 min beats all | Other | Open | Total |
|---|---:|---:|---:|---:|
| 3 min beats all | 4 | 0 | 1 | 5 |
| Other | 0 | 190 | 0 | 190 |
| Open | 1 | 43 | 81 | 125 |
| Total | 5 | 233 | 82 | 320 |

The cohorts agreed in 275 of 320 classifications. In 43 cases the earlier cohort was inconclusive and the newer cohort favored an alternative. These covered all 40 depths with negative gamma (15-minute hedging) and three depths with positive gamma (one-minute hedging). All 43 used one-minute RV, which has only one offset. The discrepancies thus reflect different scenarios. Neighboring depths share shocks. None of the 960 direct comparisons showed a significant majority in opposite directions across cohorts.

For sampling from the open, classifications agreed in 273/320 cells under the 1,920-test correction. The [opening-only analysis](../../hypothesis-checks/h3-rv-report-check/README.md) found agreement in 255/320 with correction across 960 tests. Adding the second sampling convention changes the adjusted p-values and classifications.

## Data, protocol and reproduction

- The [plan](PLAN.md) records which results were known before this comparison.
- The [earlier cohort](data/pairs_45m.csv.gz) and [newer cohort](../h3-schedule-grid-replication/pairs.csv) each contain 163,840 rows with five RVs per row. Schedules share shocks within each seed. We average three sessions after one warm-up day.
- [Direct comparisons](results/direct_45m.csv), [fixed-hedge comparisons](results/summary_45m.csv) and [classifications](results/winners_45m.csv) cover both sampling conventions for the earlier cohort. The 2,560 fixed-hedge comparisons form a separate family.
- [320 classifications](results/pooled_decisions.csv) and [960 matched comparisons](results/pooled_direct.csv) show counts, Holm-adjusted p-values, mean differences with individual 95% intervals and counts of changes exceeding 0.01 pp in either direction. Seed IDs remain separate across cohorts.
- The [simulation](run.py) reuses the original engine and sampling conventions. The [comparison script](compare.py) applies the same procedure to both cohorts. The [independent check](verify.py) reconstructs counts, means, exact two-sided binomial p-values, Holm corrections and classifications from paired CSVs.

Run from the repository root with Python 3.12 and the v5 dependencies.

```sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-phase-cohort-check/run.py --workers 3
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-phase-cohort-check/compare.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-phase-cohort-check/verify.py
```

All 409,600 RV values sampled from the open matched the earlier files within 6.66×10⁻¹⁶ pp. At 1× with positive gamma, all 10,240 values across both conventions matched the offset panel. With negative gamma, means and counts matched all six reference rows. The newer cohort matched 1,920 direct comparisons, 2,560 control comparisons and 640 classifications. Separate checks covered 3,840 direct tests and 1,280 classifications across cohorts. Every cell has 256 unique seeds.
