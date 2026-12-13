# 1. Which part of H1 reproduces the same application tape

**On the minute RV, the usual H1 was +0.06354 pp, with the same application tape +0.06399 pp** The average pair difference of “normal H1 minus H1 with repeat” is −0.00045 pp, with an individual 95% t-interval from −0.00292 to +0.00201. The entire interval fits into the working scale ±0.01 pp. The size of the discrepancies within the individual scenarios is greater. In 62 pairs, the usual H1 was lower than the result with the tape by more than 0.01 pp, in 46 pairs higher than 0.01 pp.

## Experiment

For each of them 256 seed withdraws signed applications from all dealers in the depth market 1× Negative gamma and minute-by-minute hedges. In the depths 0.5× and 2× We compare three modes on the same news and customer requests. In fixed control, dealers hold the initial hedge of each session. Under the usual rule, they recalculate the delta at their past price. In the third branch, each auction receives a pre-recorded volume with 1×. Fundamentalists and chartists react to the current state of their market. At the opening and after the last minute, basic block transfers continue to operate according to the rules of this branch.

The tape includes a warm-up day. For output, first average the daily RVs of the next three sessions inside seed. At each depth, subtract the RV of fixed control. H1 subtracts from the increase received in the small market the increase in the deep market. The source of the tape, the main minute contrast and the unit of statistical analysis are recorded in [generally](../PLAN.md). The primary test, along with five others, is included in the Holm General Amendment. The intervals below are individual.

| Step RV | H1, normal rule | H1, re-tape | Normal minus repeat, pp [95% DI] | Below/above, of 256 |
|---|---:|---:|---:|---:|
| 1 minute, basic | +0,06354 | +0,06399 | −0,00045 [−0,00292; +0,00201] | 155 / 101 |
| 5 minutes, descriptively | +0,09510 | +0,08124 | +0,01385 [+0,01103; +0,01667] | 27 / 229 |

In the minute measurement, the depth contrast is reproduced on average when transferring applications from 1×. This is the property of a particular tape and the response of other agents. The tape itself originated from a dynamic hedge of 1×. In a five-minute measurement, the usual position update added to H1 near 0.014 pp All five phases of RV include shortened extreme intervals.

## Files and reproduction

- [donor_orders.npz](donor_orders.npz) It contains seed and an array of net bids in stocks, indices - 256 seed × 4 days × 390 auctions.
- [pairs.csv](pairs.csv) contains initial paired estimates of RVs in two steps at three depths, [contrasts_by_seed.csv](contrasts_by_seed.csv) - H1 contrasts. [primary_seed.csv](primary_seed.csv) Entrance to the general statistical family. [summary.csv](summary.csv) contains averages, intervals, signs and counters relative to the threshold.
- [market_observation.py](market_observation.py) It uses the original parameters v5, the former tape generator and the phase RV function. The state includes all the variables on which the price and the next bid depend. [run.py](run.py) It implements three branches. Repeating the tape at 1× should restore the original price in the form of a sequence of returns, applications and divergence from the fundamental in all four sessions.
- [verify.py](verify.py) submits the same requests to the clearing of the full-time 100-agent engine, compares the minute daily RV with the stored data, checks the balances and collects the primary contrast from the source lines. At four seed, the maximum error RV at three depths is less 3 × 10⁻¹⁴ pp Checks for independent code and unloading are saved in [audit.json](audit.json) and [verify.json](verify.json).

Commands from the root repository:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python comparison/hypothesis-checks/six-defense-checks/01-replay/run.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python comparison/hypothesis-checks/six-defense-checks/01-replay/verify.py
```
