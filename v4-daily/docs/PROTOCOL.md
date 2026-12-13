**The Impact of Short-Dated Option Hedging on the Stability of an Agent-Based Market**

> This release retains the H1–H3 design and changes the background return process. The [validation plan](VALIDATION_PLAN.md) describes the new holdout period and the order of calibration and validation.

# Pre-analysis protocol

> **How to read the final report (p. 6).** H1 is the principal hypothesis about the daily effect of market depth. H2 and H3 are auxiliary hypotheses about the change near the close and the frequency of lower RV under long gamma. The [original protocol](https://github.com/LLIUKAPOH/0dte-hedging-simulator/blob/c002f175012c7f8c8c62ffc4543b0628079de3bf/PROTOCOL.md) gave H1 and H2 equal priority. The report organizes the questions differently. All three estimands, directions, tests and the joint Holm correction at 5% remain as specified.

How does market depth affect the feedback from delta hedging on expiration day? We calibrate external shocks to minute returns on SPY, an ETF tracking the S&P 500. Dealer exposures and depth multipliers are experimental inputs.

## Simulation design

Each session has 390 one-minute auctions. Discard the first of four sessions and average outcomes over the remaining three. Use 64 independent seeds (20261122–20261185). For each seed, hold external shocks fixed across five depth multipliers (0.5×, 0.75×, 1×, 1.5× and 2×), two gamma signs and two hedge rules. The unit of inference is a seed. The days, minutes and configurations within each seed are dependent.

The control holds the opening hedge until the close. The dynamic rule rebalances every minute. Initial positions agree within each pair. Calls expire at each close. Later opening strikes, premiums and hedges can differ as prices diverge. An additional market without options provides a validation benchmark.

For a window W and minute log returns rₜ, compute `V(W) = 100 × sqrt(sum(rₜ²))` without annualizing. At each depth D, calculate `E(D,W) = V(dynamic) − V(fixed)` in percentage points and average the paired differences over the three measured days. Windows use half-open minute indices. The full day is [0, 390), the preceding hour is [270, 330) and the final hour is [330, 390).

## Hypotheses and inference

1. **H1.** Under negative gamma, the mean of `A = E(0.5, day) − E(2, day)` exceeds zero.
2. **H2.** Under negative gamma, define `C(D) = E(D, last) − E(D, previous)`. The mean of `B = C(0.5) − C(2)` exceeds zero.
3. **H3.** Under positive gamma at 1× depth, the probability of `E(1, day) < 0` exceeds one half among nonzero pairs.

Each null includes equality and smaller values. Use one-sided tests and apply Holm’s correction to the three p-values at a familywise level of 5%. For A and B, apply one-sample t-tests to the paired seed contrasts. Report the mean, standard error, two-sided 95% t interval, skewness and outlier diagnostics. Check sensitivity using percentile bootstrap intervals from resampling whole seeds. For H3, exclude ties and use an exact binomial sign test. Report the share, its exact two-sided interval and the median difference in percentage points. Show daily effects and hourly contrasts at all five depths with pointwise 95% intervals. Base decisions on adjusted p-values and retain unsupported hypotheses. Do not use the final seeds for calibration.

## Market validation

Compare simulated and held-out SPY data on daily RV, excess kurtosis of minute returns, large moves and autocorrelation of adjacent absolute returns. Estimate correlations within sessions. Where available, compare hourly volatility profiles. Use the option-free market at 1× as the benchmark and show both gamma signs with dynamic hedging for context. Buis et al. (2024), Kawakubo et al. (2014) and Barbon and Buraschi motivate the feedback and liquidity channels. Amaya et al. (2025) provide the 0DTE comparison. A stronger effect near expiry remains an empirical question because the price can move away from the strike.
