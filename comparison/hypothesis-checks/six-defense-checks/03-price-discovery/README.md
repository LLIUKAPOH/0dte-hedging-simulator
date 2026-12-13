# Price accuracy relative to fundamental value

**Under long gamma with three-minute hedging, five-minute RV fell in all 256 pairs while absolute pricing error rose in 253.** The mean error rose from 1.359 bp with a fixed hedge to 1.445 bp with rebalancing. The primary paired difference was +0.0861 bp (individual 95% t interval +0.0803 to +0.0918).

## Comparison of full sessions

At depth 1×, 256 independent seeds generate paired news and client orders for one warm-up day and three measured days. After each auction we compare price P with the post-news public fundamental value F. Error in basis points is 10,000 × abs(ln P − ln F). We average first over minutes within a day and then over three days per seed. The control keeps its opening hedge. Dynamic hedgers use the last observed price. Five-minute RV averages all five offsets, including short boundary blocks.

| Gamma | Hedge interval | Pricing error change (bp) [95% CI] | One-/five-minute RV change (pp) | Five-minute RV declines |
|---|---:|---:|---:|---:|
| Negative | 1 minute | +0.2194 [+0.2083, +0.2306] | +0.02557 / +0.04334 | 0/256 |
| Negative | 3 minutes | +0.1600 [+0.1535, +0.1664] | +0.02193 / +0.03707 | 0/256 |
| Positive | 1 minute | +0.1087 [+0.0995, +0.1180] | +0.04636 / −0.01851 | 224/256 |
| Positive | 3 minutes | +0.0861 [+0.0803, +0.0918] | +0.02080 / −0.02684 | 256/256 |

Differences subtract the fixed control. In the primary configuration, five-minute RV fell by more than 0.01 pp in 255 pairs. The exact pointwise 95% interval for the probability of any decline (256/256) is 98.57% to 100%. Only the pricing-error contrast for long gamma and three-minute hedging enters the primary Holm family. Other comparisons and intervals are descriptive.

## A single news shock from a common starting state

Just before 14:00 New York time in session four, each sign and schedule splits into two paths with identical stock holdings, signals, variance, moneyness and fundamental value. One path continues hedging and the other freezes holdings. We apply a shock of +1, −1 or 0 conditional standard deviations for that day and half-hour. Random client orders stop at the shock auction and news stops afterward. Horizon 1 includes the shock auction. The table shows additional absolute pricing error in bp from continued hedging under long gamma and three-minute rebalancing.

| Shock | After 1 auction | After 5 | After 15 |
|---|---:|---:|---:|
| Positive | +0.3572 | +0.0590 | +0.0026 |
| Negative | +0.4307 | +0.0352 | +0.0019 |
| Zero | +0.4400 | +0.0308 | +0.0021 |

The first dealer order uses the previous price. The news-induced return relative to zero shock is initially identical across the two paths, so the first-column gap cannot be attributed entirely to news. The paired data also isolate the response relative to each path’s zero-shock case. At minute five, continued hedging raised that absolute response error by 0.0394 bp after positive news and 0.0449 bp after negative news. Both differences fell below 0.001 bp by minute 15. This isolates one shock at a specific time. Minute-by-minute fundamental value is unobservable in SPY quotes.

## Data and reproduction

- [Daily pairs](day_pairs.csv), [daily results](day_summary.csv), [exact pointwise intervals for decline probabilities](direction_intervals.csv), [primary contrast by seed](primary_seed.csv).
- [Impulse pairs](impulse_pairs.csv.gz) include log price minus log fundamental value in bp and the remaining response after subtracting the zero-shock case. The [summary](impulse_summary.csv) gives mean errors and pointwise intervals by configuration.
- [run.py](run.py) checks baseline paths against v5 or the archived 100-agent three-minute implementation. The positive shock response matches the earlier single-news study across signs and schedules within 5 × 10⁻¹⁶ in returns. [verify.py](verify.py) compares full 100-agent prices with cumulative news from the first opening and checks paired results. The maximum mean error discrepancy is below 3 × 10⁻¹² bp. See the [engine audit](audit.json), [verification results](verify.json) and [plan](../PLAN.md).

Run from the repository root.

```sh
PYTHONDONTWRITEBYTECODE=1 v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/03-price-discovery/run.py
PYTHONDONTWRITEBYTECODE=1 v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/03-price-discovery/verify.py
```
