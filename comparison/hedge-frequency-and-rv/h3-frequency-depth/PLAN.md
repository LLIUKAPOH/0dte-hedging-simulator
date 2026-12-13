# Hedge frequency and Market Depth v5

Additional check on H3. The plan is fixed before the launch of the extended grid. The outcomes for D=1 and the results for the minute-by-minute hedge on the other seed are already known. The independent unit for all comparisons remains one seed.

## Configuration and grid

Frozen v5, positive gamma dealers, initial option exposure and the usual rule of reaction to the previous price. Used 256 seed of the previous frequency test, 45000000–45000255 inclusive. For one seed, external shocks coincide at all depths and at all schedules. Four sessions of 390 minutes; the first is discarded. Each day, the initial hedge is formed when it is opened. Control keeps it until it closes, dynamic modes are updated at minute indices 0, k, 2k, ... <390 with k=1, 5 or 15. The auction, expiry and news mechanisms are preserved. Keep external shocks on. Do not use a reaction filter to your trade.

Grid - all 40 previously tested levels v5: initial 0.5; 0.75; 1; 1.25; 1.5; 1.75; 2; 2.25; 2.5; 3; 4; 6; 8; 12 and clarification 3....6.5 inclusively through 0.125. We count the intersections once. In addition, we specify the first supported point when reading only the initial 14 depths using the adjusted p of the full family. Both grids are known before launch, no additional points are added after viewing.

## Criteria and statistics

For each trajectory, we calculate 100√Σr² From minute log returns separately for each day, then average the three daily values. For each seed, we consider the pair difference Δ = RV of the first mode − RV of the second. A unit is a percentage point of the daily RV. Coincidences Δ=0 are excluded only from the sign test and the share of wins. For the average, we use all 256 pairs. All comparisons are published.

1. At each depth, we compare each of the three intervals with a fixed hedge. Precise one-way binomial sign test, H₀: P(Δ<0 | Δ≠0) ≤ 1/2, H₁: higher 1/2. “First significant depth” is the minimum depth studied with a fraction above half and Holm-adjusted p <0.05. If at subsequent depths the condition is violated, we will indicate this and the first level, from which confirmation is stored on the remaining grid. If the threshold is not reached, give the result at 12×. The average difference may have a different sign than the median.
2. Separate pair comparisons of 5 vs. 1 and 15 vs. 1 at each depth are an accurate two-sided sign test relative to 1/2; we assume both the advantage of a rare schedule and the advantage of a minute-by-minute one in advance. We report the direction, proportions and magnitude of the average effect with an individual 95% CI.
3. A direct test of the change in advantage between extreme depths, one for 5 and 15 minute intervals. For each seed I = Δ(12) − Δ(0.5), where Δ = RV of a rare schedule − RV of a minute-by-minute schedule. I>0 means that the relative effect has shifted in favor of the minute-by-minute mode. Two-way accurate sign test according to I. This test checks the change between the ends of the grid without suggesting the monotony of the dependency.
4. One Holm correction for all 202 p values (40 × 5 + 2), family level α=0.05. At each depth, we give the number of wins, draws and non-zero pairs, the exact bilateral 95% CI for the share, the average Δ and the individual 95% percentile bootstrap-DI for the average. Use 20,000 samples of whole seed with return and the same set of indexes, generator 20261122. The intervals for the mean and the share are not simultaneous on the grid; the threshold is determined by the share test. Confidence intervals describe variation within the model at fixed parameters.

## Bridging

Before interpretation, check the composition of the panel (40 × 256 × 4 trajectory), no gaps and repetitions, the coincidence of all four results for each seed at D = 1 with the previous test, no hedging bids out of schedule, the preservation of money and stocks.
