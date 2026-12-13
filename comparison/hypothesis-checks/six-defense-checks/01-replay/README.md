# How much of H1 survives replaying identical dealer orders?

**One-minute H1 was +0.06354 pp under ordinary hedging and +0.06399 pp under replay.** The mean paired difference was −0.00045 pp (individual 95% t interval −0.00292 to +0.00201). The interval lies within ±0.01 pp. In 62 pairs ordinary H1 fell more than 0.01 pp below replay, and in 46 it exceeded replay by more than 0.01 pp.

## Experiment

For each of 256 seeds we record signed orders from all dealers at depth 1× with negative gamma and minute-by-minute hedging. At 0.5× and 2× we compare three rules under identical news and client demand. The fixed hedge retains opening positions. The ordinary rule recalculates delta at each market’s previous price. Replay submits the recorded 1× quantity at each auction. Fundamentalists and chartists respond to their own market. Opening and closing block transfers follow each market’s rules.

The recording includes the warm-up day. Average daily RV across the next three sessions within seed. Subtract fixed-hedge RV at each depth and take the effect at 0.5× minus that at 2×. The [joint plan](../PLAN.md) specifies the source market, primary one-minute contrast and unit of analysis. The primary test belongs to the six-test Holm family. The intervals below are pointwise.

| RV interval | Ordinary H1 | Replay H1 | Ordinary minus replay, pp [95% CI] | Negative/positive, out of 256 |
|---|---:|---:|---:|---:|
| 1 minute, primary | +0.06354 | +0.06399 | −0.00045 [−0.00292, +0.00201] | 155 / 101 |
| 5 minutes, descriptive | +0.09510 | +0.08124 | +0.01385 [+0.01103, +0.01667] | 27 / 229 |

Replay reproduces nearly the entire mean one-minute gap for these orders and other agents’ responses. The recorded orders themselves came from dynamic hedging at 1×. At five-minute sampling, local rebalancing added about 0.014 pp to H1. All five offsets retain short boundary blocks.

## Files and reproduction

- [donor_orders.npz](donor_orders.npz) contains seed IDs and net dealer orders in shares for 256 seeds × 4 days × 390 auctions.
- [pairs.csv](pairs.csv) gives paired RV at two intervals and three depths. [contrasts_by_seed.csv](contrasts_by_seed.csv) gives H1 by seed. [primary_seed.csv](primary_seed.csv) supplies the joint test family. [summary.csv](summary.csv) reports means, intervals, signs and threshold counts.
- [market_observation.py](market_observation.py) reuses v5 parameters, the shock generator and the RV offset function. Its state contains all inputs to price and subsequent orders. [run.py](run.py) implements all three rules. Replay at 1× must reproduce returns, orders and deviations from fundamental value over all four sessions.
- [verify.py](verify.py) submits the same orders to the full 100-agent engine, compares daily one-minute RV against the archive, checks balances and reconstructs the primary contrast. The largest RV discrepancy across four seeds and three depths is below 3 × 10⁻¹⁴ pp. See [audit.json](audit.json) and [verify.json](verify.json).

Run from the repository root.

```sh
PYTHONDONTWRITEBYTECODE=1 v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/01-replay/run.py
PYTHONDONTWRITEBYTECODE=1 v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/01-replay/verify.py
```
