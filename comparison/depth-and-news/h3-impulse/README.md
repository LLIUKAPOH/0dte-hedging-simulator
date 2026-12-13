# Momentary fluctuations fade after one news

In a frozen v5, with D=1, a positive gamma and a minute-by-minute hedge, the median time of sustained response decline to 5% of the first move is equal to **3 minutes** both with the usual dealership rule and with the exclusion of the direct impact of their previous trade from the delta signal. The difference is found in the part of the trajectories, where the movement is maintained or resumed closer to the expiry.

## Comparison from a single state

At the same 256 seed as in the experiment with frequency, the normal market runs until 14:00 New York time for the fourth session. We set three options for public news in the first of the remaining ones 120 auction: +1, 0 or −1 The conditional standard deviation of the news for this day and half-hour window. Further public news and occasional customer bids are disabled (customers do not submit random bids already in the momentum auction itself). Watches before expiry, fundamentalists, trending participants and dealers continue to work. The impact shifts the fundamental log-value once; its new level is maintained. The median absolute first movement of the market log price caused by momentum is 4.44 basis points.

For each of the two rules and each sign, we compare the returns to the proper branch at zero momentum. Only 6 branches on the seed. In the usual rule, dealers take into account the full previous price. In the alternative, only when calculating delta, the price contribution of the last transaction of the entire group of dealers is subtracted. This is a specific disabling of a direct reaction in one step. Dealers continue to trade, hedge affects clearing, and trends and variances are updated on actual returns. The rule is activated from the moment of branching. The background and state before the news are common.

## Results

Lag response h is the difference in minute log returns of the impulse and control branches of one rule, divided by the module of this difference at h = 0. The direction of the pulse is checked separately. One seed is counted once in each comparison.

| Direction and rule | Median fade-time [Q1; Q3]minute | Average limited time, minutes | Even above the threshold at the last minute | Re-exceeded the threshold after ≥5 quiet minutes |
|---|---:|---:|---:|---:|
| Height, normal | 3 [2; 5] | 20,07 | 36/256 | 35 out of 254 who had a quiet interval |
| Growth, corrected | 3 [2; 4] | 11,80 | 18/256 | 19 out of 256 |
| Decrease, normal | 3 [2; 5] | 19,92 | 34/256 | 37 out of 256 |
| Reduced, corrected | 3 [2; 4] | 9,94 | 13/256 | 15 out of 256 |

Time T is the first lag from which the response module ≤5% of the initial movement for all subsequent observed minutes, including the current one. Even if the threshold is exceeded at the end of the window, we count T as 120 when calculating the bounded average. The present time of attenuation in these cases is unknown. This metric also takes into account late resurgences. For example, after a positive impulse at the 30th minute above the threshold of 2 of the trajectory of 256 under the normal rule and 0 under the corrected rule. At the last minute, 36 and 18, respectively.

| Pair comparison (normal minus corrected) | More/less/equal | Average difference [95% DI] | Holm-adjusted p |
|---|---:|---:|---:|
| Growth, T | 67 / 35 / 154 | +8.27 minutes [4,71; 12,00] | 0,00399 |
| Decrease, T | 66 / 41 / 149 | +9.98 minutes [6,29; 14,05] | 0,01990 |
| Growth, RMS | 220 / 23 / 13 | +0,1995 [0,1313; 0,2774] | 4,62·10⁻⁴¹ |
| Decrease, RMS | 221 / 22 / 13 | +0,2605 [0,1658; 0,3689] | 6,38·10⁻⁴² |

RMS is the average square residual response for lags 1-119 in units of initial price change. For positive momentum, the median RMS is 0.0142 with normal reaction and 0.0127 with correction. Strong individual responses significantly increase the average RMS difference. Table p refers to the exact two-sided sign test for paired differences among non-zero, the Holm correction for four tests. For the difference of averages, separate 95% bootstrap intervals for the whole seed are given. Time, criteria and windows are recorded in [plan](PLAN.md) before modeling (committee ad1305d). The same conditions were previously investigated on a different outcome, an additional experiment within the model.

A direct reaction to a previous trade of its own contributes to late fluctuations. They are also possible when this reaction is turned off. The market time and sensitivity of the option continue to change up to expiry, so the conclusion refers to the response to a single news item in the last two hours of a particular session. By this test, it is impossible to establish the infinite duration of the oscillations or to separate the role of the watch to the expiry from the rest of the rules of the model.

## Checks and reproductions

Commands from the root repository:

~~~sh
v5/.venv/bin/python -m unittest discover -s comparison/depth-and-news/h3-impulse
v5/.venv/bin/python comparison/depth-and-news/h3-impulse/run.py
v5/.venv/bin/python comparison/depth-and-news/h3-impulse/summarize.py
v5/.venv/bin/python comparison/depth-and-news/h3-impulse/plot.py
~~~

The engine is checked on all outputs with the source when the experiment is turned off. The target sample in all six branches checks the coincidence of states at the fork and returns before it, the absence of new customer and information shocks after the impulse, the actual initial effect of the clearing formula shock and the preservation of money and stocks.

[Schedule](impulse_decay.png) · [Summary](summary.csv) · [Pair tests](paired.csv) · [Estimates by seed](per_seed.csv) · [Minute curves](curves.csv) · [All minute paths](paths.npz). In paths.npz, the axis returns - seed × rule (observed, filtered) × sign (0, +1, −1) × lag 0-119.
