# H1 for five options positions

[Plan](PLAN.md) · [Code](run.py) · [640 paired observations](pairs.csv) · [Statistics](summary.csv)

In § 4.1 of the task, the sensitivity test of the main hypothesis is requested on at least five parameter values. For each short position size in the call, the full H1 is recalculated. In each scenario, subtract the daily RV for a fixed hedge from the RV for a minute-by-minute hedge. Then we take the difference between these two increases by 0.5× and 2×. The yields are minute, the calculation of delta at the previous price. One configuration has 100 participants and four sessions of 390 minutes. The first session is deleted.

| Dealer position | Add on 0.5× | Add on 2× | H1, pp | Individual 95% CI |
|---:|---:|---:|---:|---:|
| −325 | 0,01224 | 0,00296 | 0,00928 | [0,00757; 0,01098] |
| −487,5 | 0,03372 | 0,00543 | 0,02829 | [0,02452; 0,03206] |
| −650 | 0,06639 | 0,00857 | 0,05782 | [0,05069; 0,06495] |
| −975 | 0,16773 | 0,01688 | 0,15086 | [0,13568; 0,16603] |
| −1 300 | 0,31401 | 0,02776 | 0,28625 | [0,25917; 0,31334] |

Differences are calculated to round. All five scores are positive, with all five one-sided t-test pairs undergoing a Holm correction at a family level of 5%. When the whole scenarios are resampled, all five 95% intervals remain above zero. On the tested grid, the scores increase as the position size increases. Comparisons of neighboring sizes were not included in the family of tests.

Each size uses the same 128 independent scenarios with numbers 113,710,000–113,710 127. All 640 lines cannot be considered independent. The score for −650 differs from the original test by 64 scenarios due to the change in sample. Before launch, 256 initial average RVs in scenarios and H1 configurations are reproduced. The position size changes only in the memory of the process and is restored after each calculation.

From the root of a project with established [dependencies v5](../../../v5/requirements.txt) execute `v5/.venv/bin/python comparison/hypothesis-checks/h1-position-size/run.py`.
