# At what depth does a positive gamma stabilize the market at different hedging intervals?

In v5, minute-by-minute hedging statistically significantly reduces the daily realized volatility relative to holding the initial hedge at more than half the pairs of the value of **5,625×** and at all the following verified depths to **12×**. At intervals **5 and 15 minutes** Even the observed rate of decline at none of the 40 depths exceeds half.

## Results relative to fixed hedge

Negative effect means less RV when updating the hedge. The unit of effect is the percentage point of the daily RV. Confidence intervals refer to the average for runs, and the threshold is determined by the proportion of pairs.

| Interval | From what depth? | Depth of effect assessment | Decrease in RV | Average effect [95% DI]pp | Holm-adjusted p |
|---|---|---:|---:|---:|---:|
| 1 minute | 5,625× | 5,625× | 156/256 (60,9%) | −0,00031135 [−0,00045196; −0,00016889] | 0,0331 |
| 5 minutes | Not achieved | 12× | 125/256 (48,8%) | +0,00000363 [−0,00005540; +0,00006253] | 1 |
| 15 minutes | Not achieved | 12× | 118/256 (46,1%) | +0,00005823 [+0,00000051; +0,00011616] | 1 |

In a minute-by-minute hedge, the first observed majority — 131/256 at 4.125×. At 5.5× - 154/256, Holm-adjusted p = 0.0805. When reading only the initial 14 depths with the same correction, the first significant majority is reached at 6× (162/256). Primary 12× minute-by-minute hedge reduces RV in 192/256 pair (75.0%), meanness −0.00035641 [−0,00041624; −0,00029745] pp The frequency of stabilization at great depths is reproduced with an economically small average change in daily volatility.

## When a Rare Update Wins Every Minute

On the bilateral sign test, both rare schedules are more likely to reduce RV relative to minute-by-minute at all tested depths from 0.5× to 1.25×. In comparison with a five-minute interval, every minute begins to significantly win in the share of pairs at 2.5 ×, and in comparison with fifteen minutes - at 2.25 ×. Both changes of direction are saved on the remaining grid. There is no statistical majority support between the ranges indicated after the general amendment. For example, at 2.25×, the interval of 15 minutes is inferior to the minute-by-minute interval of 161 of 256 pairs, although the average difference between the rare mode and the minute-by-minute mode is close to zero (−0.00008288) [−0,00099802; +0,00075436] pp.

| Comparison | Rare schedules have won in the 0.5× | Average difference [95% DI]pp | Won when 12× | Average difference [95% DI]pp |
|---|---:|---:|---:|---:|
| 5 min against 1 min | 254/256 | −0,17023 [−0,18833; −0,15272] | 71/256 | +0,000360 [ +0,000286; +0,000433] |
| 15 mins against 1 min | 256/256 | −0,18217 [−0,20088; −0,16405] | 62/256 | +0,000415 [ +0,000334; +0,000496] |

For each seed, it is separately checked how the difference between 0.5× and 12× changes. The average shift at 5 min was +0.17059 [0,15310; 0,18871] pp (shift positive in 254/256 par, Holm-adjusted p ≈ 1.14·10⁻⁷⁰), at 15 min — +0.18258 [0,16445; 0,20133] n. (256/256, Holm-adjusted p ≈ 3.49·10⁻⁷⁵). Thus, the advantage at shallow depth is replaced by a small advantage of the minute-by-minute hedge at high. Comparison of extreme points allows for a non-monotonic shape of the curve between them. The advantage of a rare schedule in a thin market is relative to a minute-by-minute strategy. Primary 0.5× No dynamic schedule in any pair has lowered RV relative to holding the initial hedge.

## Design and verification

[Plan](PLAN.md) fixed in the f42ac09 committ prior to grid launch. Used 256 seed 45000000–45000255, frozen parameters v5, The initial rule of perception of prices by dealers, positive gamma and normal market shocks. The grid includes all 40 historical v5 values from 0.5× to 12×. For each day, RV is counted from all 390 minute log returns on any schedule. The first session is excluded, the following three are averaged for each seed. 40 depths × 256 seed × 4 modes = 40,960 trajectories. Estimation uncertainty is determined by 256 independent seed per point.

The threshold is determined by a one-way accurate sign test against a fixed hedge. Direct comparisons of intervals and changes in advantage between ends of the grid are bilateral. One Holm correction at α=0.05 for all 202 checks, including two checks of the change in advantage. 95% intervals for the average individual, obtained on 20,000 paired bootstrap samples of whole seed. The full panel is checked, no hedging bids are out of schedule and money and stock retention is checked. At D=1, all 1,024 results for the individual trajectories were exactly the same [frequency-test](../h3-frequency/README.md). This is an additional experiment on the previous seed; the threshold refers to the mesh studied and the sample size.

[Average effects and intervals at each depth](tables.md) · [Schedule vs. fixed hedge](vs_frozen.png) · [Schedule vs. minute-by-minute](vs_minute.png) · [All 200 point comparisons](summary.csv) · [Paired contrasts between extreme depths](endpoints.csv) · [Thresholds for both nets](cutoffs.csv) · [Reference values of RV](raw.csv).

From the root of the repository for reproduction:

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency-depth/run.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency-depth/summarize.py
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-frequency-depth/plot.py
~~~
