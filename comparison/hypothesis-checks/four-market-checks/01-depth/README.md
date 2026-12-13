# Liquidity withdrawal after strong movement

At negative gamma and a nominal depth of 1×, the minute-by-minute hedge added to the daily minute RV **0.0242 pp** In a market of constant depth. If the depth fell by half for five minutes at random moments, the increase was **0.0322 pp** After large movements with the same duration of liquidity withdrawal, it has reached **0.0420 pp** Thus, the depth reduction itself and the time when it occurs are important.

| Depth within the session | Proportion of minutes with half depth | Addition RV from hedge, pp | Average absolute price divergence hedge/control, % control price |
|---|---:|---:|---:|
| Permanent | 0% | +0,02421 | 0,00550% |
| Reduced at random time | 14.50% | +0,03218 | 0,00661% |
| Reduced after the movement of the reference price | 14.50% | +0,04199 | 0,00703% |
| Reduced after the movement of its own price | 14.69% control / 15.33% hedge | +0,05036 | 0,00747% |

## How to separate the time of departure from the duration

Used 256 common for the whole series seed on frozen v5. Dealers consider delta at the past price. Within each scenarios, there are four general news and client requests sessions, the results counted in three sessions after warming up. The inclinations of all liquidity providers’ applications are reduced. The same volume of flow shifts the log price twice as much in the episode auction.

The event schedule is based on a hedge-independent support branch with a constant depth of 1×, a fixed hedge and the same shocks. The depth drops from the next minute after the change in the reference price for the module more than two input sigma. Each episode lasts five auctions, after which the depth is restored. The event is not carried over the half-hour limit, and at least one ordinary minute is left between episodes. The random schedule in each half hour of each given day accurately preserves the number and duration of episodes, changing the position of their beginning. The four locations are averaged inside the seed.

For an additional mode, each branch was allowed to respond to its own previous yield. In the line of this test, the increase in effect already includes the change in the number of episodes due to hedge. The experiment identifies the effect of a predetermined depth reduction within v5. Motives for leaving, queuing, cancelling applications and spoofing were not measured here.

## The power of testimony

In the primary family, there are four two-way pair comparisons with negative gamma, depth of 1×, and minute-by-minute hedges. Individual 95% t-intervals are calculated by the whole seed; the bootstrap of whole seed gave close boundaries. All four comparisons passed the Holm Amendment. The unit of distance difference between prices is lower - a percentage point of the value expressed as % of the price.

| Indicator | After movement minus constant depth | After movement minus random time |
|---|---:|---:|
| Daily RV supplement, pp | +0,01778 [0,01594; 0,01963] | +0,00981 [0,00848; 0,01114] |
| Absolute distance of trajectories pp | +0,00153 [0,00142; 0,00164] | +0,000423 [0,000386; 0,000459] |

When compared with the same care in random time, the effect on the increase of RV is positive in 240 out of 256 pairs, at an absolute distance - in the 255. The average difference in RV gain due to the choice of the moment is slightly less than the operating threshold of 0.01 pp, and the interval crosses this threshold. Compared to constant depth, the entire range of RV increment difference is above the threshold.

## Basic hypotheses

| Regime | H1 in minute step, pp | H2 in minute step, pp | H3: decreases from 256, steps RV 1/3/5/15 |
|---|---:|---:|---:|
| Permanent | +0,06288 | +0,03793 | 2 / 234 / 235 / 220 |
| Accidental episodes | +0,08870 | +0,05311 | 0 / 227 / 239 / 215 |
| Episodes at reference price | +0,11304 | +0,06273 | 1 / 218 / 235 / 219 |
| Episodes at their own price | +0,18754 | +0,11719 | 1 / 170 / 197 / 195 |

Within each regime, the Holm Amendment covers all 12 secondary issues. All decisions coincided with a constant depth. H1 and H2 are supported at each measurement step. H3 with a positive gamma of 1× is supported for RV steps of 3, 5, 15 minutes; minute step reductions are rare. These tests refer to the initial hypotheses within each regime. Intermode changes H1/H2 and frequency decreases in the table are descriptive.

## Reproduction

From the root of the project `.venv/bin/python comparison/hypothesis-checks/four-market-checks/01-depth/run.py`. [Plan before launch](PLAN.md), [code](run.py), [four primary contrasts](primary.csv), [Statistics H1-H3](hypotheses.csv), [Levels by market configuration](levels.csv), [numerical reconciliation with full v5](audit.json).

In [pairing](pairs.npz) The array rv has axes "mode, (sign gamma, depth), step RV, window, fixed / minute hedge, seed". The displacement array contains an average of the observed minutes 100 × abs(S_active / S_fixed − 1) in % prices. Price levels are continuous from the start of heating. In thin_pct, the fraction of minutes of reduced depth is given separately by branch; reference_calendar stores the event schedule for all four days. The axle signatures and seed numbers are in the same archive.
