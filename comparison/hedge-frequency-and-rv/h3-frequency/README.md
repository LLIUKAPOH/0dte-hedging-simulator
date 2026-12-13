# Does the frequency of delta hedging affect H3?

In v5, at positive gamma and base depth, a rarer hedging reduces the average gain to daily realized volatility (RV). A hedge every 5 or 15 minutes still increases the RV relative to the fixed one when the hedge is opened. If, with a minute-by-minute update, a direct price reaction to a group of dealers’ past transaction is excluded from delta’s calculation, the increase to RV is also reduced.

## Design and statistics

[Plan](PLAN.md) fixed in the c446b7d committ to 256 new seed. Dealers update the entire target hedge with a selected interval. In all modes, clearing, variance estimation and RV measurement remain minute. Same shocks within seed, total fixed control, three measured days after day of warming, one statistical unit per seed. The conditions are the same as the original H3 in v5, except for an explicitly variable schedule or signal. The new sample is independent of the previous 64 and 256 seed.

| Regime | Compared to | Below is the RV | Individual 95% CI share | Average difference RV, pp [individual 95% CI] | Holm-adjusted p |
|---|---|---:|---:|---|---:|
| 1 minute | fixed-weight | 4/256 | 0,43–3.95% | +0,04841 [+0,04224; +0,05507] | 1 |
| 5 minutes | fixed-weight | 1/256 | 0,01–2.16% | +0,01989 [+0,01863; +0,02120] | 1 |
| 15 minutes | fixed-weight | 2/256 | 0,09–2.79% | +0,01796 [+0,01679; +0,01919] | 1 |
| 5 minutes | 1 minute | 197/256 | 71,30–81.97% | −0,02852 [−0,03454; −0,02300] | 3,03·10⁻¹⁸ |
| 15 minutes | 1 minute | 199/256 | 72,14–82.68% | −0,03045 [−0,03664; −0,02478] | 3,23·10⁻¹⁹ |
| 1 min trade-adjusted | 1 minute | 232/256 | 86,37–93.90% | −0,02830 [−0,03400; −0,02309] | 1,92·10⁻⁴³ |

An accurate one-way sign test checks the winning percentage above 1/2. For six comparisons, the Holm correction is used; no one else. The table shows the exact individual binomial intervals for frequencies and bootstrap intervals for the average difference over the whole independent seed. [All effects, including median](summary.csv).

## What explains the mechanism test

In normal v5, the dealer at t uses the clearing price t−1. From the clearing formula, it follows that the volume of hedge Q at the previous auction gave a contribution of Q/Σλi to the log price with other applications fixed. In the experimental mode, only the input to the delta score is replaced by log(S) − Q/Σλi. Transactions are executed at the actual price, and volatility for delta is calculated from actual returns. The total result of one direct channel outage in the dealer's rule is evaluated, including the subsequent change in trajectory. The combined effect of dealers making transactions at the same time is checked. In between 5 and 15 minutes, the previous auction always went without a hedging deal. Both implementations give exactly the same RV values on all 256 seed for each of these schedules.

Descriptively, even with the correction, the minute-by-minute mode reduced the RV relative to the frozen hedge by only 6/256 pairs; the average gain remains +0.02011 pp. The main comparisons support increased fluctuations within the model through reaction to the latest dealer deal. Market news and customer shocks come in all day. To separately test the attenuation after a single pulse, you need an experiment with a common background and disengaged subsequent shocks, with a paired control branch without momentum, one time before the expiry on both branches and predefined measurement windows.

Kawakubo, Izumi and Yoshimura matched the closing session hedge against the ability to file a new bid once the hedge error is reached in one lot. In their continuous double auction, a chain of deals could emerge. In our auction, at least one minute passes between the settlements of hedge, and the bidding and settlement of RV continue regardless of the dealer’s schedule. [Article, sections 5.2–5.3 and figures 6, 8–10](https://www.jstage.jst.go.jp/article/jaciii/18/4/18_558/_pdf).

## Repetition from the root of the repository

The environment and frozen v5 inputs are used. The study catalogue contains one common copy of the two-switch engine.

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency/run.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency/mechanism/run.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency/summarize.py
~~~

[RV for each seed and schedule](raw.csv) · [RV after amendment](mechanism/raw.csv).
