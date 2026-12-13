# H2 and time to expiry

Additional check after viewing the main H2. In the original v5, the remaining time in the delta formula decreases from 390 minutes to one. In control scenarios, the dealer uses the maximum of the actual balance and 120 minutes. This rule applies every day, including the warm-up day. Payout date, position closing, news profile, variance update and transaction schedule are the same. A fixed hedge does not recalculate the delta within the session, so a single reference path is suitable for both comparisons.

For negative gamma, the original 64 seed is repeated. The original hourly contrast of each pair is checked against the v5 archive. In both embodiments, we consider a change in the hedge effect between the last and penultimate hours at a depth of 0.5 × minus the same change at a depth of 2 ×. A normal watch gives +0.03670 pp, limited −0.00739 pp The pair difference is +0.04410 pp (individual 95% t-interval from +0.03180 to +0.05639). This is the full effect of changing the clock in the dealer’s signal, including further divergence of market trajectories. The inspection is of an exploratory nature.

From the root of the project in the environment with dependencies v5:

```sh
python comparison/hypothesis-checks/h2-expiry-clock/run.py
```
