# How the volatility input to delta changes the hedging effect

Updating volatility from each market’s own returns dampened one-minute hedging effects in v5. Using the fixed-hedge control’s volatility instead nearly doubled H2 under negative gamma. Under positive gamma, the mean five-minute effect changed sign even though RV fell in most pairs.

## Comparing volatility signals under identical shocks

Dealers recalculate orders every minute using their own previous auction price and a variance estimate known before clearing. After each auction, the v5 EWMA updates to 0.97 × previous variance + 0.03 × squared return, subject to its original floor. We always measure RV from the market’s own returns.

- **Own EWMA** uses the original v5 signal.
- **Control EWMA** uses the paired fixed-hedge market’s estimate at the same depth before each auction, including the open. Both markets share external shocks. This counterfactual isolates feedback through the signal.
- **Opening EWMA** holds each dealer’s opening estimate fixed intraday while actual returns continue to update the estimate for the next day.

Each depth has a common fixed control because opening and closing transfers leave prices unchanged and fixed hedgers do not trade intraday. Under short gamma, H2 compares the final-hour change in the hedging effect at 0.5× and 2×. Under long gamma at 1×, H3 measures the fraction of declines in daily RV. We also report mean RV changes relative to the control. Each of 256 paired scenarios has one warm-up session and three measured sessions. Five-minute RV averages all five offsets, retaining boundary blocks.

| Outcome | Own EWMA | Control EWMA | Opening EWMA |
|---|---:|---:|---:|
| H2, minute RV, pp | +0.04067 | +0.07985 | +0.06402 |
| H2, five-minute RV, pp | +0.03386 | +0.06045 | +0.05045 |
| Average hedge effect at +γ, minute RV, pp | +0.04636 | +0.14346 | +0.10368 |
| One-minute RV declines out of 256 | 2 | 1 | 3 |
| Average hedge effect at +γ, five-minute RV, pp | −0.01851 | +0.01209 | −0.00170 |
| Five-minute RV declines out of 256 | 224 | 182 | 189 |

## Effect sizes and uncertainty

The two prespecified contrasts subtract the own-EWMA effect from the control-EWMA effect. One-minute H2 rose by 0.03918 pp (95% CI 0.03003 to 0.04834, Holm-adjusted p = 7.83 × 10⁻¹⁵). Increases exceeded 0.01 pp in 118 pairs and decreases exceeded it in 22. Under long gamma, the mean one-minute effect rose by 0.09710 pp (0.07156 to 0.12264, Holm-adjusted p = 2.31 × 10⁻¹²). Increases exceeded 0.01 pp in 97 pairs and decreases in 4. The median difference of +0.00437 pp shows how strongly large changes affect the mean. The [primary tests](../primary_family.csv) include intervals and a bootstrap over independent seeds.

Under long gamma with control EWMA, five-minute RV fell in 182 pairs and rose in 74. Changes exceeded 0.01 pp in 173 declines and 65 increases. The total increases outweighed the declines. The pointwise 95% binomial interval for the share of declines is 65.1–76.6%. The majority and mean answer different questions. Opening-EWMA and five-minute comparisons are descriptive.

## Reproduction

Run from the repository root.

~~~sh
v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/04-volatility/run.py
v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/04-volatility/verify.py
~~~

The second command requires the thresholds from check 6. See the [plan](../PLAN.md), [RV by window and seed](pairs.csv.gz), [hedge effects and decline shares](levels.csv), [rule comparisons](changes.csv) and [primary contrasts by seed](primary_seed.csv). RV is in percent of the relevant window and differences in pp. The fields `lower` and `higher` count strict changes. The fields `lower_001` and `higher_001` count changes beyond ±0.01 pp.

The implementation uses common external shocks and aggregate v5 clearing. The [baseline audit](audit.json) checks returns and orders against the full 100-agent engine. The [independent verification](full_agent_audit.csv) repeats the modified rules in memory using the full v5 function and agent balances for five seeds. The maximum absolute return discrepancy was at most 2.24 × 10⁻¹³. Trade decisions, variance paths, volumes and residual delta also matched within the verifier’s tolerances.
