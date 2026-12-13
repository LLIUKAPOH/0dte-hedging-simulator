# 3. How accurately the market price reflects the fundamental value

**With a positive gamma and a hedge every three minutes, the five-minute RV declined in all 256 pairs, and the average absolute deviation from the fundamental rose in 253 pairs.** The average deviation was 1.445 bp in a dynamic hedge and 1.359 bp in a fixed one. Primary difference +0.0861 bp, individual 95% t-interval from +0.0803 to +0.0918. In this configuration, a smaller five-minute RV was followed by a less accurate price.

## Comparison of full sessions

Depth 1×, 256 independent seed with paired news and customer flow, one day of warm-up and three days of measurements. Each auction is compared to the true public value for the simulator after the news. The error in the base points is 10,000 × |ln P − ln F|. The order of averaging is first minutes of the day, then three days of one run. In fixed control, a stock hedge is set at each opening and held all day. In dynamic branches, the dealer uses the price available before the auction. The average five-minute RV includes all five phases with shortened blocks at the boundaries.

| Gamma | hedge | Change in price error, b.p. [95% DI] | Change RV1/RV5, pp | RV5 declines |
|---|---:|---:|---:|---:|
| Negative | 1 minute | +0,2194 [+0,2083; +0,2306] | +0,02557 / +0,04334 | 0/256 |
| Negative | 3 minutes | +0,1600 [+0,1535; +0,1664] | +0,02193 / +0,03707 | 0/256 |
| Positive | 1 minute | +0,1087 [+0,0995; +0,1180] | +0,04636 / −0,01851 | 224/256 |
| Positive | 3 minutes | +0,0861 [+0,0803; +0,0918] | +0,02080 / −0,02684 | 256/256 |

All differences subtract fixed control. The threshold of 0.01 pp refers to changes in RV. In the basic configuration, the five-minute RV decrease exceeded this threshold of 255 pairs. Exact individual 95% probability interval **anyone** 256 out of 256 decreases from 98.57% to 100%. The main finding in the Holm family relates to a price error with a positive gamma and a hedge every three minutes. The rest of the comparisons and intervals are descriptive.

## One news item from the general state

Fourth session, before the auction at 14:00 New York. For each gamma sign and schedule, both branches inherit the same stock stock, signal condition, variance estimate, distance to strike and fundamental. In the first, dealers continue to update the hedge, in the second they keep the stock available to the fork. Serve +1, −1 or 0 A conditional standard deviation of the public news of that day and half an hour. In the auction itself, we further disable random customer applications, and after the first auction, new news. Horizon 1 is the price of the first auction with momentum. The table shows **extra-absolute error of price** if the hedge is continued, in the b.p., for a positive gamma and schedule three minutes.

| Impulse | In 1 auction | In 5 | In 15 |
|---|---:|---:|---:|
| Positive | +0,3572 | +0,0590 | +0,0026 |
| Negative | +0,4307 | +0,0352 | +0,0019 |
| Zero | +0,4400 | +0,0308 | +0,0021 |

At the first minute, the dealer still uses the previous price. The initial change in return from the news itself relative to zero momentum is the same when the hedge continues and freezes. Therefore, the error difference in the first column cannot be attributed entirely to the reaction to this news. In the paired data, the response deviations from the new fundamental are available minus the zero pulse of the same branch. At the fifth minute, the continuation of the three-minute hedge with a positive gamma increased the module of such an error by an average of 0.0394 bp with positive news and by 0.0449 bp with negative news. By the fifteenth minute, both differences are less than 0.001 bp. It is an experience with isolated momentum at a given time. In real SPY quotes, the fundamental value is hidden minute by minute.

## Data and reproduction

- [Daytime pairs](day_pairs.csv), [daily statistics](day_summary.csv), [exact individual intervals of probability of reduction](direction_intervals.csv), [primary contrast in seed](primary_seed.csv).
- [Impulse pairs](impulse_pairs.csv.gz) contain the log-price minus the log-fundamental in the b.p. and separately the residue of the reaction after subtracting the zero momentum. [Summary](impulse_summary.csv) Contains average level errors and point intervals for each configuration.
- [run.py](run.py) Verifies the initial dynamics with the standard v5 or archival 100-agent implementation of the three-minute schedule. The positive impulse response for each sign and schedule is checked against the earlier single news model; the maximum yield error is less 5 × 10⁻¹⁶. [verify.py](verify.py) Independently compares the full prices from the 100-agent calculation with the accumulated news feed since the opening of the first day and compares the initial pairs. The maximum error of the average distance is less 3 × 10⁻¹² b.p. [Testing of the core](audit.json), [discharge-check](verify.json), [preplan](../PLAN.md).

From the root of the repository:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python comparison/hypothesis-checks/six-defense-checks/03-price-discovery/run.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python comparison/hypothesis-checks/six-defense-checks/03-price-discovery/verify.py
```
