# Three-minute hedging versus a hedge-error threshold

At comparable trade counts, threshold hedging reduced residual portfolio delta and increased turnover. Mean five-minute RV was slightly higher than under three-minute hedging for both gamma signs.

## Selection on a separate sample

At 1× depth, dealers hold 650 call units with a common sign. Scheduled hedging updates at minutes 0, 3, …, 387. The threshold rule calculates target holdings before each auction using the previous price, available EWMA and time to expiry. Dealers close the entire gap if its absolute size strictly exceeds the threshold. With proportional positions of one sign, this is equivalent to individual thresholds proportional to dealer weights. We compare both rules with each other and with the fixed hedge.

We select thresholds separately by gamma sign on 128 training seeds using only the number of auctions with aggregate dealer trades exceeding 10⁻⁹ shares in absolute value. Opening and closing transfers outside the auction are excluded. The first order after the opening hedge is zero. Delta changes can be negligible far from the strike, so actual scheduled trading frequency falls slightly below 129 per day.

The initial grid is 0, 1, 2, 4, 8, 16, 32, 64, 128, 256 and 650 shares. We bisect an interval where the frequency difference changes sign up to ten times. For multiple intervals we choose the one with a tested endpoint closest to the target, breaking ties by the lower left endpoint. We retain the tested threshold with the smallest discrepancy and choose the smaller threshold for ties. The procedure does not assume monotonicity outside the grid.

For short gamma the selected threshold is 11.7890625 shares, yielding 127.146 updates per day versus 127.167 on schedule. For long gamma it is 11.6640625 shares, yielding 127.169 versus 127.159. We save the thresholds and training-table hash before evaluating 256 new seeds. The frequency tolerance is 5%.

## Results from the test sample

| Indicator | −γ, timer | −γ, threshold | +γ, timer | +γ, threshold |
|---|---:|---:|---:|---:|
| Updates per day | 127.26 | 124.55 | 127.26 | 126.74 |
| Total turnover, shares per day | 2 129 | 2 966 | 2 132 | 3 149 |
| Average absolute residual delta, shares | 13.26 | 11.37 | 13.37 | 11.72 |
| Average minute RV per day, % | 0.99878 | 1.00254 | 0.99765 | 1.02276 |
| Average five-minute RV per day, % | 1.02224 | 1.02821 | 0.95833 | 0.96710 |

On new scenarios, mean trading frequency differed from the schedule by −2.13% under short gamma and −0.41% under long gamma. Both fall within tolerance. Individual scenarios can still differ substantially.

The primary comparison subtracts scheduled five-minute RV from threshold-based RV. Under short gamma the mean change was +0.00596 pp (individual 95% CI +0.00488 to +0.00705, Holm-adjusted p = 5.02 × 10⁻²²). Under long gamma it was +0.00877 pp (+0.00704 to +0.01050, Holm-adjusted p = 1.73 × 10⁻¹⁹). Both means fall below 0.01 pp, but the long-gamma interval includes that benchmark. The 256 pairs comprise 215 increases and 41 declines under short gamma, 206 increases and 50 declines under long gamma. Increases exceeded 0.01 pp in 52 and 63 pairs respectively. No declines exceeded 0.01 pp.

Relative to the fixed hedge, long-gamma five-minute RV fell in 256/256 scheduled pairs and 223/256 threshold pairs. Under short gamma both rules raised five-minute RV in all 256 pairs. One-minute RV, turnover and risk estimates are descriptive. Post-auction residual delta equals actual stock holdings plus option delta in shares, recalculated with the new price, updated EWMA and remaining time. We measure it each minute before the final settlement auction. RV averages all offsets and retains both session boundaries.

These rules change both trading times and quantities, so the experiment cannot isolate timing at fixed turnover. Risk measures local stock sensitivity. We do not estimate cash costs, dealer profits or an optimal trading schedule.

## Reproduction

Run in order from the repository root.

~~~sh
v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/06-threshold/run.py fit
v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/06-threshold/run.py evaluate
v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/04-volatility/verify.py
~~~

[Plan](../PLAN.md), [calibration](calibration.csv), [training counts by seed](calibration_counts.csv.gz), [thresholds](locked_bands.json), [test panel](pairs.csv.gz), [levels](levels.csv), [paired changes](changes.csv), [primary contrasts by seed](primary_seed.csv), [Holm correction and bootstrap](../primary_family.csv). The field `schedule` identifies each of three rules. The fields `trades` and `turnover` give daily trade counts and shares traded. The field `residual` gives mean absolute residual delta across minutes. All metrics are averaged within seed.

The [schedule and fixed-hedge audit](audit.json) uses the previously tested full engine. The [threshold audit](full_agent_audit.csv) reproduces minute-by-minute trading on five seeds in the full 100-agent v5 implementation. Trading minutes matched exactly. The maximum absolute return discrepancy was below 1.9 × 10⁻¹⁴.
