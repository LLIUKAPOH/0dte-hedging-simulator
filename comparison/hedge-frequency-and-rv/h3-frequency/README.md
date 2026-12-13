# Does the frequency of delta hedging affect H3?

With positive gamma at baseline depth, rebalancing every 5 or 15 minutes raised daily realized volatility (RV) by less on average than rebalancing every minute. Both schedules still raised mean RV relative to a fixed opening hedge. Removing the direct price impact of the previous dealer trade from the delta calculation also reduced the increase under one-minute hedging.

## Design and statistics

The [plan](PLAN.md) was recorded in commit `c446b7d` before running 256 new seeds independent of the earlier sets of 64 and 256. Dealers rebalance fully at the chosen interval. Auctions, variance updates and RV sampling remain minute by minute. Within each seed all schedules share external shocks and one fixed-hedge control. We discard one warm-up day and average three sessions for each seed. Only the schedule or price signal changes from baseline v5 H3.

| Hedge rule | Comparator | Pairs with lower RV | Individual 95% CI for share | Mean RV difference in pp [individual 95% CI] | Holm-adjusted p |
|---|---|---:|---:|---|---:|
| 1 minute | fixed hedge | 4/256 | 0.43–3.95% | +0.04841 [+0.04224, +0.05507] | 1 |
| 5 minutes | fixed hedge | 1/256 | 0.01–2.16% | +0.01989 [+0.01863, +0.02120] | 1 |
| 15 minutes | fixed hedge | 2/256 | 0.09–2.79% | +0.01796 [+0.01679, +0.01919] | 1 |
| 5 minutes | 1 minute | 197/256 | 71.30–81.97% | −0.02852 [−0.03454, −0.02300] | 3.03·10⁻¹⁸ |
| 15 minutes | 1 minute | 199/256 | 72.14–82.68% | −0.03045 [−0.03664, −0.02478] | 3.23·10⁻¹⁹ |
| 1 min, adjusted price signal | 1 minute | 232/256 | 86.37–93.90% | −0.02830 [−0.03400, −0.02309] | 1.92·10⁻⁴³ |

The one-sided exact sign test asks whether the probability of lower RV exceeds 1/2. We applied Holm correction across six comparisons. There were no ties. Intervals use exact binomial limits for proportions and bootstrap samples of complete independent seeds for mean differences. See [all effects, including medians](summary.csv).

## The role of the previous dealer trade

At time t, the v5 dealer uses the clearing price at t−1. Holding other orders fixed, the previous combined hedge volume Q contributed Q/Σλᵢ to the log price. We substitute log(S) − Q/Σλᵢ only in the delta calculation. Trades still execute at actual prices and actual returns determine volatility. The effect includes subsequent changes to the price path and captures dealers trading together. For five- and 15-minute hedging, no hedge trade occurs at the preceding auction, so the two implementations yield identical RV for every one of the 256 seeds.

Even after adjusting the delta input, one-minute hedging lowered RV relative to the fixed hedge in only 6/256 pairs, with a mean increase of +0.02011 pp. Dealer responses to their previous trade contribute to fluctuations in this model. News and client shocks continue throughout the day. Studying a single impulse would require a matched control with no impulse, identical time to expiry, no subsequent shocks and prespecified measurement windows.

Kawakubo, Izumi and Yoshimura compared session-end hedging with placing an order as soon as the hedge error reached one lot. Their continuous double auction allowed a chain of trades. Our auctions separate hedge updates by at least one minute. Trading and RV measurement continue regardless of the dealer schedule. See the [article, sections 5.2–5.3 and figures 6, 8–10](https://www.jstage.jst.go.jp/article/jaciii/18/4/18_558/_pdf).

## Reproduction

Run from the repository root with the v5 environment and frozen inputs. Both variants share a simulator in this directory.

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency/run.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency/mechanism/run.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency/summarize.py
~~~

[RV for each seed and schedule](raw.csv) · [RV with the adjusted signal](mechanism/raw.csv).
