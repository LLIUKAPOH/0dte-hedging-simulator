# H2 and time to expiry

This exploratory check follows the baseline H2 analysis. In v5, time to expiry in the delta formula falls from 390 minutes to one. The alternative rule uses the greater of the remaining time and 120 minutes each day, including the warm-up. Settlement, closing trades, news, variance updates and trading times remain unchanged. The fixed hedge never updates delta intraday, so both rules share that control path.

We reuse the original 64 seeds under negative gamma and check each hourly contrast against the v5 archive. H2 compares the change in the hedging effect from the penultimate to the final hour at 0.5× versus 2× depth. The standard clock yields +0.03670 pp and the 120-minute floor yields −0.00739 pp. Their paired difference is +0.04410 pp (individual 95% t interval +0.03180 to +0.05639). This measures the full effect of changing the clock, including subsequent divergence of price paths.

Run from the repository root with the v5 environment active.

```sh
python comparison/hypothesis-checks/h2-expiry-clock/run.py
```
