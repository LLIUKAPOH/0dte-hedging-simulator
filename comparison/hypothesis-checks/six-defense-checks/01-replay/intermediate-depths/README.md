# One application tape at depths of 0.75× and 1.5×

Interim H1 test for the same 256 scenarios as in [starting-up](../README.md). Dealers with negative gamma are hedged every minute. In each market, a regular hedge and repeat orders with 1× are compared to a fixed position. The contrast H1 is the difference between these RV increases at lower and higher depths. At a 5 minute step, all five measurement shifts are averaged within a day.

| Step RV | H1 in a conventional hedge, pp | H1 when repeated, pp | Normal minus repeat, pp [individual 95% CI] |
|---|---:|---:|---:|
| 1 minute | +0,02516 | +0,02651 | −0,00136 [−0,00199; −0,00072] |
| 5 minutes | +0,03674 | +0,03453 | +0,00221 [+0,00146; +0,00296] |

At the intermediate depth pair, a conventional hedge boosted RV more strongly in the small market at 255 out of 256 scenarios in the minute step and in all 256 in the five minute step. When repeating the tape, the numbers are the same. The average difference between the rules and their intervals is ±0.01 pp. At initial depths of 0.5× and 2×, the five-minute difference was greater (+0.01385pp). The scores refer to two selected pairs and one sample.

[Plan](PLAN.md), [paired](pairs.csv), [summary](summary.csv). From the root of the project run `.venv/bin/python comparison/hypothesis-checks/six-defense-checks/01-replay/intermediate-depths/run.py`. The script compares the tape with the saved applications and checks the regular and fixed branches on four scenarios using the regular v5 engine.
