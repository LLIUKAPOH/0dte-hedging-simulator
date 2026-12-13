**The Impact of Short-Dated Option Hedging on the Stability of an Agent-Based Market**

> Preserved source protocol H1–H3. In this issue, only the background return process has been changed. The new inspection period and the order of fixing the model are specified in [VALIDATION_PLAN.md](VALIDATION_PLAN.md).

# Pre-analysis protocol

Research question: How does market depth affect the feedback from delta hedging on expiration day? The two main issues have the same priority. It's a controlled experiment inside a model. The real calibration tool is SPY, an exchange-traded fund on S&P 500. Dealer positions and depth multipliers are scripted. Calibration sets the scale of external minute changes and the seasonal news profile at 13 half-hour intervals before the tests.

## Simulation design

One step is a minute. 390 minutes in a session. There are four sessions in each run: the first is completely discarded, then average the three-day scores. 64 independent seed (20261122–20261185). Inside each seed, we reuse the same external shocks for all scenarios and compare them in pairs. Different minutes, days of a single run and depth levels inside the seed are not considered independent observations. Five counter depth multipliers: 0.50, 0.75, 1, 1.50, 2. Complete diagram: two opposite dealer position signs × five depths × two modes. The control holds the original hedge during the session, the experiment updates it. At the beginning of the experiment, the positions coincide. At the following openings, the number of options coincides, but the strike, premium and initial hedge are calculated on the already divergent market conditions. Every day the series of options expires. A separate technical regime without options serves as a basic test of the market.

For the window W we consider V(W))=100 sqrt(sum(r_t²)), where r_t are minute log returns. Unit V and absolute differences are the percentage points of volatility for the corresponding window, without annual recalculation. For each seed and level D, calculate E(D,W)=V(dynamic)−V(frozen), then average by day. Windows: all day, previous hour [270.330), last hour [330,390). The clock windows are of equal length. The depth levels are the input parameters of the model, not the historical estimate of the order book.

## Hypotheses and inference

1. H1 (main, all day). With negative gamma, the mean A=E(0.5, day)−E(2, day) is positive.
2. H2 (equivalent, expiry). For negative gamma, the mean B =[E(0.5,last)−E(0.5,previous hour]−[E(2,last)−E(2,previous hour] positively.
3. H3 (additional). With positive gamma and D=1, the probability of getting E(1, day)<0 is greater than 1/2 among non-zero pairs. This is a check of the frequency of stabilization on runs.

The null hypothesis in each case is that the parameter is less than or equal to the boundary, the alternative is strictly larger. Family level 0.05, Holm correction on three issues. For A and B, a one-sided t-test for independent pair contrasts; reporting average, standard error, bilateral 95% t-interval and asymmetry/emission diagnosis. As a sensitivity test, we show the percentile bootstrap interval of the average by seed. For H3, precise one-way binomial sign test (zero pairs excluded); fraction with exact bilateral interval and median difference in pp Individual intervals, decisions on adjusted p. We show E and hourly contrast at ALL five depths at 95% intervals. No confirmation is permissible. The final seed is not used for settings.

## Testing of typicality

On the chronologically deferred segment of data on SPY and the model market, we compare the daily realized volatility, excess kurtosis of minute returns, the frequency of large movements and the dependence of modules of neighboring returns. When data is available, the volatility profile by the hour. Correlations only within sessions. The validation model object is fixed in advance: D=1 without options, plus both gamma modes with dynamic hedge for context. Reverse risk, gamma sign and liquidity constraints are motivated by Buis et al. (2024), Kawakubo et al. (2014), Barbon & Buraschi (Gamma Fragility); comparison for 0DTE – Amaya et al. (2025). The last hour is the project hypothesis, not the automatically proven consequence of the expiry approach: the price may go far from strike.
