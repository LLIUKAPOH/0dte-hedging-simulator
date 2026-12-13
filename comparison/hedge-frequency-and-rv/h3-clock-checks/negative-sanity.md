# Short call dealers, negative gamma

In v5, at a depth of 1×, the average of the possible beginnings of the observation blocks gives predominantly an increase in the measured RV at the three timetables studied. The result for one beginning of a block sometimes has the opposite sign. In all comparisons, holding the initial hedge serves as control. In the table, 256 pairs on the previous seed, three days in a pair. Phase 0 means countdown from the opening, all phases are averaged within each seed while maintaining a full day with short end blocks. A single phase is possible for 1/1.

| hedge/RV, min | Phase 0 elevations | Average difference, pp | Increases after phase averaging | Average difference, pp | Above +0.01 pp after average |
|---|---:|---:|---:|---:|---:|
| 5 / 15 | 0 | −0,000161 | 256 | +0,012336 | 182 |
| 3 / 3 | 155 | +0,000103 | 256 | +0,038437 | 256 |
| 1 / 1 | 255 | +0,024049 | 255 | +0,024049 | 222 |

For 5/15 in phases 0, 5, 10, the decrease occurs in all 256 pairs, each of these phases decreases less than 0.01 pp. When shifted by one minute relative to the opening in all 256 pairs, the RV is above the control. The second scheme with the same number of complete blocks in each phase also gives an increase of 256/256 pairs after averaging, the average difference is +0.011986 pp. Phase dependence is maintained with negative gamma.

## Size of minute movements at the edges of the grid

At 299,520 returns and 768 daily values per line. Minute values are represented as a percentage of log-yield. Comparison with the control mode at the same depth takes into account the change in the underlying volatility of the model itself.

| Depth | hedge | Median daily RV, % | 99.9th percentile of minute motion module, % | Module maximum, % | Minute with module above 1% |
|---|---|---:|---:|---:|---:|
| 0,5× | fixed | 1,14014 | 0,32859 | 1,05153 | 1 |
| 0,5× | Every minute | 1,21152 | 0,34255 | 1,04003 | 2 |
| 12× | fixed | 0,84806 | 0,29111 | 1,02978 | 1 |
| 12× | Every minute | 0,84863 | 0,29125 | 1,03055 | 1 |

The change is noticeable in the median daily RV at shallow depth. The largest deal of the group of dealers in the measured sessions was 478.01 units of the underlying asset at 0.5× and 463.02 at 12×. From the delta call range [0,1] a limit of 650 for one intraday group application with a given total exposure. With all processed transactions, checks were carried out on the finiteness of price and returns, the preservation of money and shares, and the correctness of the schedule.

Tests characterize the numerical behavior of this sample. The volume of the position, linear reaction of the price to the application and the simultaneity of dealers are set in the model. Clearing allows for an arbitrary price shift with a sufficiently large flow, credit and short sales are available without a limit. In order to transfer conclusions to the market, separate observations of depth and option positions are needed.

[Diagnostic plan](PLAN-negative.md) · [Phase results](negative_phases.csv) · [Allocations and balance checks](negative_tails.csv) · [Reproduceable script](negative_sanity.py)

From the root of the project

```sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-clock-checks/negative_sanity.py
```
