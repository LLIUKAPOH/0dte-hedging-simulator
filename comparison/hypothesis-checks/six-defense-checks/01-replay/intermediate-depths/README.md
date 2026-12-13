# Replaying identical orders at 0.75× and 1.5× depth

This H1 check uses the 256 scenarios from the [original replay](../README.md). Short-gamma dealers rebalance every minute. At each depth, compare ordinary hedging and replay from 1× against the fixed hedge. H1 subtracts the effect in the deeper market from that in the shallower one. Five-minute RV averages all five offsets within each day.

| RV interval | Ordinary H1 (pp) | Replay H1 (pp) | Ordinary minus replay, pp [individual 95% CI] |
|---|---:|---:|---:|
| 1 minute | +0.02516 | +0.02651 | −0.00136 [−0.00199, −0.00072] |
| 5 minutes | +0.03674 | +0.03453 | +0.00221 [+0.00146, +0.00296] |

For both rules, the RV effect was larger in the shallower market in 255 of 256 scenarios at one-minute sampling and all 256 at five minutes. Both mean differences and their intervals lie within ±0.01 pp. At 0.5× and 2× the five-minute difference was larger (+0.01385 pp). These results cover two selected depth pairs and one sample.

[Plan](PLAN.md), [paired data](pairs.csv), [summary](summary.csv). Run `v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/01-replay/intermediate-depths/run.py` from the repository root. The script checks replay against saved orders and validates the ordinary and fixed rules on four scenarios using the original v5 engine.
