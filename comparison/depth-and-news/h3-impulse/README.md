# How quickly does a single news shock fade?

At D = 1 with positive gamma and minute hedging in v5, the median response fell to 5% or less of its initial magnitude and stayed there after **3 minutes** under both delta rules. Removing the direct impact of dealers’ previous trade from their delta signal mainly affected paths with persistent or renewed fluctuations near expiry.

## Branching from the same market state

We reuse the frequency study’s 256 seeds. Each market runs normally until 14:00 New York time in session four. In the first of 120 remaining auctions the news shock is +1, 0 or −1 conditional standard deviations for that day and half-hour. We disable random client orders from that auction onward and all subsequent news. The new log fundamental value persists. Time to expiry continues to fall while fundamentalists, chartists and dealers remain active. The median absolute initial log price response was 4.44 basis points.

For each of two rules we compare the positive and negative shocks with that rule’s zero-shock control, giving 6 branches per seed. The standard rule uses the preceding auction price. The filtered rule subtracts the previous dealer group order’s price contribution only when calculating delta. Dealers still trade and move prices. Trends and variance update using actual returns. Both rules begin at the branch point and share the same pre-shock history.

## Results

At lag h the response equals the difference in minute log returns between the shock and control branches under the same rule, divided by the absolute initial difference at h = 0. We analyze each shock sign separately and count each seed once per comparison.

| Shock and rule | Median decay time [Q1, Q3], min | Mean capped time, min | Above 5% in final minute | Above 5% again after ≥5 quiet minutes |
|---|---:|---:|---:|---:|
| Positive, standard | 3 [2; 5] | 20.07 | 36/256 | 35/254 eligible paths |
| Positive, filtered | 3 [2; 4] | 11.80 | 18/256 | 19/256 |
| Negative, standard | 3 [2; 5] | 19.92 | 34/256 | 37/256 |
| Negative, filtered | 3 [2; 4] | 9.94 | 13/256 | 15/256 |

T is the first lag at which the absolute response falls to 5% or less of the initial move and stays there throughout the observed window. If it exceeds the threshold at the end, we use T = 120 in the capped mean. True decay time is unknown for those paths. After a positive shock, 2 of 256 standard paths and 0 filtered paths were above the threshold at minute 30. By the final minute the counts were 36 and 18.

| Paired comparison (standard minus filtered) | Higher / lower / equal | Mean difference [95% CI] | Holm-adjusted p |
|---|---:|---:|---:|
| Positive, T | 67 / 35 / 154 | +8.27 minutes [4.71; 12.00] | 0.00399 |
| Negative, T | 66 / 41 / 149 | +9.98 minutes [6.29; 14.05] | 0.01990 |
| Positive, RMS | 220 / 23 / 13 | +0.1995 [0.1313; 0.2774] | 4.62·10⁻⁴¹ |
| Negative, RMS | 221 / 22 / 13 | +0.2605 [0.1658; 0.3689] | 6.38·10⁻⁴² |

RMS is the root mean square response over lags 1–119 in units of the initial price move. After positive shocks, median RMS was 0.0142 under the standard rule and 0.0127 under the filtered rule. A few large responses raise the mean difference. The p-values come from exact two-sided sign tests on nonzero paired differences with Holm correction over four tests. Pointwise 95% intervals for mean differences use whole-seed bootstrap draws. The [plan](PLAN.md) specified timing, criteria and windows before simulation. Earlier studies used these conditions for another outcome.

Direct feedback from the previous dealer trade contributes to late fluctuations, which can also occur without that feedback. The expiry clock and option sensitivities keep changing. This experiment covers a single shock during the last two hours of one session. It cannot establish indefinite persistence or isolate the expiry clock from the other market rules.

## Checks and reproduction

Run the following commands from the repository root.

~~~sh
v5/.venv/bin/python -m unittest discover -s comparison/depth-and-news/h3-impulse
v5/.venv/bin/python comparison/depth-and-news/h3-impulse/run.py
v5/.venv/bin/python comparison/depth-and-news/h3-impulse/summarize.py
v5/.venv/bin/python comparison/depth-and-news/h3-impulse/plot.py
~~~

With the intervention off, we compare all engine outputs with the original. Across all six branches we check common initial states and pre-shock returns, the absence of subsequent client and news shocks, the initial response implied by the clearing equation and conservation of cash and shares.

[Plot](impulse_decay.png) · [Summary](summary.csv) · [Paired tests](paired.csv) · [Estimates by seed](per_seed.csv) · [Minute curves](curves.csv) · [All minute paths](paths.npz). The axes of `returns` in `paths.npz` are seed × rule (observed, filtered) × shock (0, +1, −1) × lag (0–119).
