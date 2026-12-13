# Three-minute hedge on new scenarios v5

Depth 1×, gamma, 256 new scenarios (47000000–47000255). All modes use the same external shocks within scenarios. Dealers either keep the initial hedge or update it every three minutes. In a synchronized hedge, all 20 dealers trade in one phase of the cycle. In a spaced hedge, they are distributed between phases by groups of 6-7 people, each with 130 scheduled updates per session.

## The result

For 3/5, the synchronous and spaced hedge decreased RV relative to fixed at 256 of 256 pairs with positive gamma and increased in all 256 with negative. This is done at each of the five displacements, the average within the seed, and both boundary rules. Four major tests gave Holm-adjusted p 3.45 × 10⁻⁷⁷ everyone. The majority was checked in a pre-selected direction.

In the table, the number of decreases from 256. The arrow connects the countdown from the opening and the average for all phases inside the seed. Coverage is the whole trading day. No one in all 120 slices.

| Comparison | 3/3, +γ | 3/3, −γ | 3/5, +γ | 3/5, −γ |
|---|---:|---:|---:|---:|
| Synchronous with fixed | 123 → 256 | 109 → 0 | 256 → 256 | 0 → 0 |
| Separated with fixed | 256 → 256 | 0 → 0 | 256 → 256 | 0 → 0 |
| Spread with synchronized | 256 → 236 | 0 → 145 | 173 → 218 | 106 → 86 |

At 3/3 and a positive gamma, the countdown from the opening gave a small majority of increases in synchronous trading (133 out of 256, average +0.000067 pp, all changes less than 0.01 pp modulus). Shifts of one and two minutes gave respectively 256 and 254 decreases. Separation of transactions at the previous countdown also gave 256 decreases. With a negative gamma relative to a fixed hedge, most remain on the upside. By directly comparing the two schedules, a one-minute shift of observations completely reverses the result for each sign: the spaced gives a higher RV at +γ and a lower at −γ in all 256 pairs. Phase 0 and 2 give the opposite picture. These comparisons are descriptive.

## Files and reproduction

- [Plan before launch](PLAN.md) It sets four basic checks. All refer to a five-minute RV, full day and synchronous hedge versus fixed.
- [Paired data](pairs.csv) contain the three-day average RV of each mode for one seed, gamma sign, step, coating, and phase. Meaning `pooled` It is a phase average within a single seed. In `full` All 390 minutes are used. In `equal` All phases have the same number of full blocks.
- [All 120 comparisons](summary.csv) include decreases, increases, draws, average pp difference and both strict ±0.01 pp thresholds In the name of the contrast, the first is the mode from which the RV of the second is subtracted. Adjusted p is given for the main family. Slices on individual biases use the same 256 scenarios.

From the root of the project with established dependencies v5

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-three-minute-replication/run.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-three-minute-replication/summarize.py
~~~
