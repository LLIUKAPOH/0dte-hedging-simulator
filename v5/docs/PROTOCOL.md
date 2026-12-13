**The Impact of Short-Dated Option Hedging on the Stability of an Agent-Based Market**

# Pre-analysis protocol for v5

This replication preserves the original hypotheses and dealer rules. We fix the news response and amplitude at the values selected in the earlier autocorrelation study before examining the final seeds.

> **How to read the final report (p. 6).** H1 is the principal hypothesis about the daily effect of market depth. H2 and H3 are auxiliary hypotheses about the change near the close and the frequency of lower RV under long gamma. The [original protocol](https://github.com/LLIUKAPOH/0dte-hedging-simulator/blob/c002f175012c7f8c8c62ffc4543b0628079de3bf/PROTOCOL.md) gave H1 and H2 equal priority. The report organizes the questions differently. All three estimands, directions, tests and the joint Holm correction at 5% remain as specified.

## Research question

How does market depth change the feedback from delta hedging on expiration day? H3 asks how often hedging stabilizes the market. SPY, an ETF tracking the S&P 500, supplies calibration data. Dealer exposures and depth multipliers are experimental inputs.

## Paired design

Each auction represents one minute. We run four 390-minute sessions, discard the first and average each outcome across the remaining three. We use 64 independent seeds from 20261122 through 20261185. Within each seed, the same external shocks drive both gamma signs, five depths (0.5×, 0.75×, 1×, 1.5× and 2×) and two hedging rules. Each seed contributes one observation per test.

Dealers either rebalance every minute or hold their opening hedge until the close. Initial positions match. Each call expires at the end of its trading day. Subsequent days retain equal option quantities across the pair, but the opening strike, premium and hedge reflect the price path in each market. We use a separate market without options for validation.

For a window W, define `RV(W) = 100 × sqrt(sum(r_t²))` using one-minute log returns. We report volatility in percent without annualization and differences in percentage points. At depth D, compute `E(D,W) = RV(dynamic) − RV(fixed)` within each seed and session, then average across measured sessions. The windows cover the entire session, the preceding hour [270, 330) and the final hour [330, 390).

## Hypotheses

1. **H1 · Daily effect.** For negative dealer gamma, the mean of `E(0.5, day) − E(2, day)` exceeds zero.
2. **H2 · Change near the close.** For negative gamma, let `G(W) = E(0.5, W) − E(2, W)`. The mean of `G(final hour) − G(preceding hour)` exceeds zero.
3. **H3 · Frequency of stabilization.** For positive gamma at baseline depth, the probability of `E(1, day) < 0` exceeds one half among pairs with a nonzero difference.

## Inference

The null in each test includes equality and all smaller values. Apply Holm’s correction across the three one-sided tests at a familywise level of 5%.

For H1 and H2 use one-sample t-tests on paired seed contrasts. Report the mean, standard error, two-sided 95% t interval, skewness and outlier diagnostics. Check sensitivity using percentile bootstrap intervals with whole seeds as the resampling unit.

For H3 exclude ties and use the exact binomial sign test. Report the share, its two-sided exact interval and the median paired difference in percentage points. Show the daily and hourly effects at all five depths with individual 95% intervals. Base decisions on adjusted p-values. Retain unsupported hypotheses and exclude the final seeds from calibration.

## Market validation

Compare the option-free market at baseline depth with a chronological SPY holdout. Examine daily RV, excess kurtosis of minute returns, large moves and autocorrelation of adjacent absolute returns. Compute correlations within sessions and compare hourly volatility profiles when available. Include both gamma signs with dynamic hedging for context.

Buis et al. (2024), Kawakubo et al. (2014) and Barbon and Buraschi motivate the feedback and liquidity channels. Amaya et al. (2025) provide the 0DTE comparison. H2 remains an empirical question within the model because the stock can move far from the strike before expiration.
