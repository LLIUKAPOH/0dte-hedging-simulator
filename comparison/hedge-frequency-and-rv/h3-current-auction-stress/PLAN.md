# H3 with delta evaluated at the current clearing price

> **Reporting note added after the runs.** The design below records the original test families. The released sample excludes the 50-agent diagnostic under §2.2. The statistical scripts reconstruct its contribution to the original Holm adjustment in memory and export only configurations with at least 100 agents. The 10/50 mix contains 100 agents including clients and dealers.

The original H3 predicts that under positive dealer gamma, rebalancing lowers daily RV in a majority of nonzero pairs. Before this stress test, an independent series (89,000,000–89,000,255) showed reductions with current-price delta at 1× depth, 650 units and one-minute hedging for both one- and five-minute RV.

## Design

Reuse 256 seeds (48,000,000–48,000,255) across panels. Pair the fixed opening hedge, lagged delta and current-price delta. Preserve the strike, opening rule, maturity, lagged EWMA variance and settlement conventions of v5. Discard one warm-up session and measure three sessions. Share standardized news, client shocks and daily scales. Vary only the specified multipliers. Preserve realized normalized client flow when client counts change.

At a rebalancing auction, the log price change x solves `Lx + H + UΔ(x) − A = 0`. L is the aggregate demand slope in absolute value, H is dealer stock inventory, U is positive call exposure and A is other net demand at x = 0. The left side increases strictly with x. Between hedge trades use the ordinary auction. The clearing price updates all agents’ states.

## Panels

Rebalance synchronously every 1, 3, 5 or 15 minutes from the open. Independently sample returns every 1, 3, 5 or 15 minutes.

- **Depth.** Use the 40 original depths from 0.5× to 12× with 40 fundamentalists, 20 chartists, 20 clients and 20 dealers holding 650 units in total.
- **Population.** At nominal depth 1× and 650 units, use the [original 19 settings](../../hypothesis-checks/agent-population-behavior/PLAN.md) including the excluded diagnostic. Vary population, composition, group totals, agent responses and chartist memory. Two descriptive controls isolate depth and the chartist order cap in the 10/50/20/20 mix. Changing composition without scaling individual orders changes effective depth.
- **Exposure and flows.** At 1× with baseline composition, compare 0, 325, 650 and 1,300 units. All three rules must agree at zero. Separately multiply client orders or news amplitude by 0.5 or 2 at 650 units. Count shared baseline cells once.

Keep the open and close in every offset grid, including partial boundary blocks. Compute percentage RV from block log returns and average over offsets and three days within each seed. Use the opening grid for descriptive comparisons. At one-minute hedging, describe the penultimate and final hours [270, 330) and [330, 390) using offsets local to each window. The original 21 population settings for these windows included the two controls and the excluded diagnostic.

## Tests

1. For unique daily cells with positive exposure and RV averaged over offsets, compare current-price hedging with the fixed hedge using one-sided exact sign tests. Compare current and previous prices with two-sided exact sign tests. Apply Holm at 5% separately in each family. The two additional 10/50 controls and lagged versus fixed comparisons are descriptive.
2. At each of the 40 depths and each RV interval, compare three-minute hedging with one-, five- and 15-minute schedules under positive gamma using paired two-sided sign tests. Apply Holm at 5% to 480 comparisons. A schedule wins against all alternatives only if all three comparisons show a significant majority in its favor.
3. Compare one-minute current-price hedging in the original 18 alternative population settings against baseline using exact McNemar tests on paired decrease indicators. Apply Holm to 72 tests over four RV intervals. Also report the mean change from baseline.

Record counts of decreases, ties, increases and absolute changes exceeding 0.01 pp in either direction, together with the mean change. Use pointwise intervals and resample entire seeds. Days, offsets and depths within a seed are dependent. Restrict depth claims to the tested grid. Verify the historical rule against paired data, check zero exposure and grid coverage, and compare selected paths with an independent clearing solver.
