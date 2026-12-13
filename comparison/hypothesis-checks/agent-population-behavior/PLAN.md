# Agent composition, behavior and the three hedging hypotheses

> **Reporting note added after the runs.** The design below records the original test families. The released sample excludes the 50-agent diagnostic under §2.2. The statistical scripts reconstruct its contribution to the original Holm adjustment in memory and export only configurations with at least 100 agents. The 10/50 mix contains 100 agents including clients and dealers.

Keep v5 market parameters fixed. Reuse the 256 seeds 48,000,000–48,000,255 from the previous experiment. Pair minute-by-minute rebalancing with a fixed opening hedge. Discard the first of four 390-minute sessions. Check baseline RV against all full windows in the earlier study.

## Population and trading rules

Counts follow the order fundamentalists, chartists, clients and dealers.

1. Start at 40/20/20/20. The original population grid included 20/10/10/10 (excluded diagnostic) and 80/40/40/40. Preserve market depth, the aggregate chartist order cap, client flow variance and total option exposure of 650 units. Space individual parameters evenly across their original ranges.
2. In the 50/10/20/20, 20/40/20/20 and 10/50/20/20 mixes, hold each fundamentalist’s mean slope and each chartist’s maximum order fixed. Effective depth equals nominal depth times the number of fundamentalists divided by 40. The chartist cap in shares equals the number of chartists. Test H3 at nominal 1× depth. A normalized 10/50 control restores baseline group totals.
3. Multiply chartist orders by 0, 0.5, 1 or 2. The baseline lookback range is 3–30 minutes.
4. Multiply the response to the existing price gap by 0.5, 1 or 1.25 while keeping the response to fresh news fixed.
5. Cross the 0.5 and 2 chartist multipliers with the 0.5 and 1.25 price-gap multipliers.
6. For 20 chartists, vary the equally spaced moving average periods over 5–10, 10–20 or 20–30 minutes. Hold the other settings fixed.

Each seed supplies common news and daily multipliers. For 10 clients, sum pairs of the original 20 Gaussian shocks and divide by √2. For 40 clients, use (z + u)/√2 and (z − u)/√2 for each original shock z and independent draw u. Dividing aggregate flow by √N preserves the individual shock distribution and the realized aggregate flow.

## Tests

Under short gamma, H1 compares daily hedging effects at 0.5× and 2×. H2 compares the change in that gap from 14:00–15:00 to 15:00–16:00 New York time. Under long gamma at 1×, H3 tests for a majority of daily RV reductions. Average full-window RV across offsets and measured days within each seed. The RV intervals are 1, 3, 5 and 15 minutes.

Use one-sided paired t-tests for H1 and H2 and an exact one-sided sign test for H3 excluding ties. Apply Holm at 5% across configurations and all three hypotheses, separately for one-minute sampling and for the three longer intervals together. For changes from baseline, use two-sided paired t-tests for H1 and H2 and exact McNemar tests for H3, with two analogous Holm families excluding baseline self-comparisons.

Report individual 95% t intervals for H1 and H2 and use 0.01 pp as a magnitude benchmark. For H3, show switches in both directions and the mean RV difference in pp. Inference is conditional on the scenarios. Observations within a seed are dependent.
