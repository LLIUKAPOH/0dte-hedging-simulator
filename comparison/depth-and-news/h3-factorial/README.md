# Why the rate of stabilization decreased with positive gamma

With a base depth of D=1 and a positive gamma for each of the 64 seed (20261122–20261185), two strategies are compared: dealers keep the initial hedge or update it every minute. E effect – average daily realized volatility in a dynamic hedge minus the same value in a fixed hedge, in pp Each seed is three days after the day of warm-up. Stabilization stands for E<0. For each combination of parameters, the fixed and dynamic markets are re-run with the same initial shocks. 512 runs (64×2×4) were performed without recalibration. Daily values aggregated by seed for extreme variants coincide with the initial results v4 and v5 with a tolerance of 1e-12 pp.

| Option | Share of new public news, immediately reflected in price | Amplitude | Stabilization | Average E, pp | Median E, pp. |
|---|---:|---:|---:|---:|---:|
| v4 | 77.10% | 1,09395 | 13/64 | +0,03032 | +0,01043 |
| Just an accelerated reaction | 91.94% | 1,09395 | 3/64 | +0,03879 | +0,02067 |
| Just a reduction in amplitude | 77.10% | 0,98748 | 9/64 | +0,03763 | +0,01659 |
| v5 | 91.94% | 0,98748 | 1/64 | +0,04515 | +0,02602 |

At baseline amplitude, one accelerated reaction reduced the proportion of stabilized pairs by 15,625 pp. At the initial reaction, one decrease in amplitude gave a difference −6.25 pp The following shows how confidently each change is determined on 64 paired trajectories. On the average value of E, the two single changes were +0.00847 and +0.00731 pp respectively.

## Accurate pair check after reviewing the results

For each seed, two indicators of strict stabilization (E < 0) were compared. "Acquired" means stabilization only after a parameter change, "lost" - only before it. McNemar's precise two-sided test compares these two numbers. The same classifications are included in the denominator of the share, and in the absence of all changes, the test gives p = 1. The engine settings and sampling are the same.

| Change relative to v4 at D = 1 | Acquired/lost | Share difference, pp [95% DI] | Exact p | Holm-adjusted p |
|---|---:|---:|---:|---:|
| Speed up the reaction | 0 / 10 | −15,63 [−28,51; −0,33] | 0,00195 | 0,00781 |
| Reduce the amplitude | 0 / 4 | −6,25 [−16,64; +5,22] | 0,125 | 0,250 |

The Holm correction covers five comparisons of this additional test at D = 1. The family consists of four changes in one parameter with a fixed second and a transition from v4 to v5. The conclusion about acceleration at the initial amplitude is significant. Four shifts with a decrease in amplitude is not enough to conclude that the probability of stabilization is reduced. When analyzing four single-factor comparisons simultaneously across the grid, 14 Holm-adjusted p depths for the same two rows are 0.0664 and 1,000. [All five comparisons](exact_pairs.csv) · [Deep grid](../h3-depth-factorial/exact_pairs.csv)

The CI in the table is a conservative individual interval for the probability difference. For the share of gains and losses among all 64 seed, 97.5% Klopper-Pearson intervals are calculated. The difference boundaries are obtained by subtracting the opposite boundaries, which gives a coverage of at least 95% for one contrast. The initial table contains descriptive percentile intervals of 20,000 seed repeat samples. With four losses, its interval from −12.50 before −1.56 pp underestimates uncertainty for a decision about significance. For the interaction of the four modes, a descriptive assessment is maintained. [Couples bootstrap contrasts](contrasts.csv)

Of the 13 negative pairs v4, four changed sign with any single intervention, six with one acceleration, but survived with one decrease in amplitude, two more changed sign only with a joint change. One pair stabilized in all four variants; the other 51 in all four were destabilized. No zero pairs.

## Diagnostics of the mechanism

For one minute, r is the return on the dynamic market, f is the return on the fixed pair, h is the contribution of the actually filed hedge bid to the auction log yield (net bid divided by the aggregate demand slope). u=r−h is the contribution of the remaining bids in the dynamic market state. Exact equality is used for each day

    RV_dynamic − RV_frozen = 100 × [Σ h² + 2Σ hu + Σ(u²−f²)] / (||r||₂ + ||f||₂).

First, all the terms are counted for one day with its own denominator, then the average for the days and seed. The first component reflects the square of the hedge’s own price impact, the second one strengthens or compensates the hedge for the rest of the movement in the same minute, the third one reflects the difference between the other trades on the diverged trajectories. This is an accounting decomposition, it is not an independent causal test of each component.

On average, at 64 seed, the second term changed from −0.00483 to +0.01106 pp; the contribution of the proper square increased by 0.00143 pp, and the contribution of the trajectory change decreased by 0.00248 pp. 12 pairs that have changed the sign, the second component on average **remained negative**but decreased moduloically from 0.01499 to 0.00466 pp The average E in these 12 pairs went from −0.00422 to +0.00465 pp. The dealer’s rule is the same everywhere: Hedging a position at the past price before the current clearing. In a fixed market, autocorrelation of adjacent minutes fell from 0.155 to 0.041 at one acceleration; with one decrease in amplitude, to 0.136; in v5, to 0.029. The reduction in compensation is consistent with a weakening of the continuation of the price movement, but the experiment does not single out autocorrelation as the only intermediate mechanism.

From the root of the repository: `v5/.venv/bin/python comparison/depth-and-news/h3-factorial/run.py`. Uses the unchanged v5 engine, only the tables of this study are rewritten. [Final evaluations](summary.csv), [signage](transitions.csv), [pair contrasts and intervals](contrasts.csv), [Results for each seed](seeds.csv).
