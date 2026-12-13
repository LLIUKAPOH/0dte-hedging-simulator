# H1 at five dealer position sizes

[Plan](PLAN.md) · [Code](run.py) · [640 paired observations](pairs.csv) · [Statistics](summary.csv)

Section 4.1 requires at least five values for a parameter affecting the principal hypothesis. We vary the dealers’ aggregate short call position. At each depth, the effect is daily RV with minute-by-minute rebalancing minus RV with the hedge fixed at the open. H1 subtracts the effect at 2× from that at 0.5×. Dealers calculate delta at the previous auction price. We use one-minute returns, 100 participants and four sessions of 390 minutes, discarding the first session.

| Dealer position | RV change at 0.5× (pp) | RV change at 2× (pp) | H1 (pp) | Individual 95% CI |
|---:|---:|---:|---:|---:|
| −325 | 0.01224 | 0.00296 | 0.00928 | [0.00757, 0.01098] |
| −487.5 | 0.03372 | 0.00543 | 0.02829 | [0.02452, 0.03206] |
| −650 | 0.06639 | 0.00857 | 0.05782 | [0.05069, 0.06495] |
| −975 | 0.16773 | 0.01688 | 0.15086 | [0.13568, 0.16603] |
| −1 300 | 0.31401 | 0.02776 | 0.28625 | [0.25917, 0.31334] |

We calculate differences before rounding. All five one-sided paired t-tests reject the null after Holm correction at the 5% familywise level. All five 95% bootstrap intervals stay above zero when resampling entire scenarios. H1 increases with position size on this grid. We did not test differences between adjacent sizes.

The same 128 independent scenarios (113,710,000–113,710,127) appear at each size, so the 640 rows are dependent across sizes. The estimate at −650 differs from the original 64-scenario result because the sample changed. Before running the study, the script reproduces 256 baseline mean RV values across the original H1 scenarios and configurations. It changes position size in memory and restores it after each calculation.

Install the [v5 dependencies](../../../v5/requirements.txt) and run `v5/.venv/bin/python comparison/hypothesis-checks/h1-position-size/run.py` from the repository root.
