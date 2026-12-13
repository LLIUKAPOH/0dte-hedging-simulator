# H3 with different frequency of transactions and price observations

H3 sensitivity study after the main series. Used v5 at positive gamma and a base depth of 1×. The previous 64 seed and 256 seed experiments were taken at hedge frequency. The results in the two samples are shown separately. The market parameters are fixed in v5.

**Hedging interval** determines when the dealer recalculates the position in minute auctions. We compare three intervals (1, 5 and 15 minutes) with a fixed one when opening the hedge. For each schedule, we model our own trajectory on the same external shocks.

**Step of measuring RV** determines what price changes the researcher sees on the trajectory already obtained. From the beginning of each session, we sum up minute log-returns within consecutive non-overlapping blocks of 1, 5 or 15 minutes. All 390 minutes are included in one block, the boundaries of the blocks are tied to the opening. For each day, take the 100 × square root from the sum of the squares of the block yields, then average the three daily RVs inside the seed. Control and active mode are always measured in one step. The results relate to this measurement phase and this timetable.

## Number of pairs with a decrease in RV and average difference

In each cell, the number of seeds of 256 for which the average for the three sessions of the RV has decreased is first indicated, then the average difference of "active hedge minus fixed" in percentage points of the daily RV is given. No one's here.

| Dealer updates hedge | Measurement in 1 minute | In 5 minutes | In 15 minutes |
|---|---:|---:|---:|
| Once a minute | 4 · +0,048411 | 228 · −0,018763 | 192 · −0,004174 |
| Every 5 minutes | 1 · +0,019894 | 215 · −0,000029 | 0 · +0,000156 |
| Every 15 minutes | 2 · +0,017965 | 176 · −0,000013 | 153 · −0,000004 |

When a minute-by-minute hedge changes the sign of the average effect, if you observe prices in increments of 5 or 15 minutes. Intermediate multidirectional movements are partially offset by the addition of log-incomes. On the original 64 seed at the same three scales, hedge reduced RV by 1, 61 and 54 pairs, respectively. The first number refers to the average for three sessions. When counting for individual sessions, a decrease in minute RV was observed in 20 of 192 days and at least once in 17 of 64 seed.

With rare hedges and rare observations, the differences with fixed control can be very small modulo. For example, a decrease of 215 out of 256 pairs at both intervals of 5 minutes corresponds to an average difference of only −0.000029 pp. This is a description of the trajectories of the simulator in the specified method of measurement.

Measurement steps are examined after reviewing the results of the main H3. Descriptive estimates are given without new decisions on confirming hypotheses. In [summary-table](summary.csv) The 95% interval for the mean is calculated separately in each cell by a percentile bootstrap of 20,000 samples of whole paired seed. The days of one seed and the different ways of measuring its trajectory are related. Averages, intervals and counters are derived from [daily values for each seed](raw.csv).

## Reproduction

From the root of the project in an environment with dependencies v5

~~~sh
python comparison/hedge-frequency-and-rv/h3-rv-sampling/run.py
(cd comparison/hedge-frequency-and-rv/h3-rv-sampling && python -m unittest discover -v)
~~~

The script checks the preservation of money and shares, the dealer’s schedule and the coincidence of the minute RV of each pair with the published value with absolute tolerance 10⁻¹³ pp For 256 seed, all four modes are checked, for the original 64, fixed and minute-by-minute. In raw.csv, the columns day1, day2, day3 are daily RVs in percent, mean_rv is their average. In summary.csv, the columns wins and ties are the number of decreases and coincidences according to seed, days_lower are the number of decreases on individual days, seeds_any_day_lower are the number of seed with at least one such day.
