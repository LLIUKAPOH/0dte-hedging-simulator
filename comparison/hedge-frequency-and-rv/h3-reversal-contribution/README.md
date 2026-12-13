# How lagged hedge trades amplify reversals

At depth 1× with positive gamma and one-minute hedging, amplified reversals accounted for 51.1% of the mean gap in daily RV measured at one-minute intervals between previous-price and current-price delta (paired scenario bootstrap, 95% CI 49.5–52.8%). This share depends on how we classify reversals and allocate interactions across minutes.

Before the new dealer trade, compare the direction of the previous auction’s price move with the move implied by all other orders in the current state. Opposite directions identify a reversal. In the previous-price branch, the lagged dealer order reinforced 89.0% of reversals, accounting for 45.3% of all interior minutes. The simulator clears once per minute and does not model the sequence of trades within a minute.

| Price used for delta | Mean daily RV, one-minute sampling (%) | Five-minute sampling (%) |
|---|---:|---:|
| Fixed hedge | 1.00440 | 1.01130 |
| Always previous | 1.05021 | 0.99262 |
| Current only with an amplified reversal | 0.96940 | 0.98197 |
| Current only in other minutes | 0.97276 | 0.98752 |
| Always current | 0.90071 | 0.98070 |

Each hybrid path identifies reversals from its own state and a hypothetical previous-price order. Switching to the current price on amplified reversals first contributes 0.08081 pp. Switching those minutes last contributes 0.07205 pp. Averaging the two orders gives 0.07643 pp of the 0.14950 pp gap. At five-minute sampling the descriptive estimate is 0.00874 of 0.01193 pp (73.2%). This simulator diagnostic uses the move implied by other orders before clearing.

A separate decomposition compares one-minute RV under previous-price hedging with the fixed hedge. Selected minutes contribute +0.06342 pp directly (+0.04765 from aligned directions and +0.01577 from squared impact), other minutes contribute −0.02789 pp directly and price paths diverging over time add +0.01028 pp indirectly. The total is +0.04581 pp. This comparison uses a different control from the 51.1% attribution.

[Plan and formulas](PLAN.md) · [Code](run.py) · [256 paired scenarios](pairs.csv) · [Means and 95% intervals](summary.csv). Run `v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-reversal-contribution/run.py` from the repository root. Both decompositions reconcile exactly in every scenario. One-minute log returns for the three reference rules matched the previous implementation on four scenarios. Columns `lo` and `hi` give individual percentile intervals from 10,000 resamples.
