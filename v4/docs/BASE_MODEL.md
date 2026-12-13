> This is a description of the general auction and the original specification v3. The numbers in the verification section refer to v3. For new shocks, current parameters, and independent verification of this version, see WEB [README](../README.md) and [calibration](FIT_PROTOCOL.md).

# How the model market is structured

The simulator answers the question of how the depth of the market changes the effect of dealer transactions on the price of the underlying asset on the expiry day. At every minute auction, fundamentalists put up demand curves, and trend traders, customers, and dealers indicate how many stocks they want to buy or sell. A single auction price balances supply and demand. The relationship between volatility and hedging arises through executed bids.

## Participants and units

Prices and money are measured in conventional monetary units, positions in contingent shares. In the model **100 individual participants** with their own money and positions. Fundamentalists 40, trend traders 20, options market customers 20, option dealers 20. 650 units of option position means a total exposure of 650 shares at delta equal to one. The multiplier is already on. Interpreting this value as 650 standard contracts would overstate the volume of the hedge.

## One trading day

1. **Discovery.** The strike of a new European call is equal to the opening price of $K=S_0$ of that session. Each dealer receives a predetermined positive or negative option position of $n_j$. One customer for each dealer holds the opposite position. They exchange the Black-Scholes premium and shares for the original delta-hedge at the opening price. These are bilateral transactions at a fixed price. There is no separate night income between days.
2. **Applications.** In the minute $t$, the fundamental log price of $f_t$ receives general news. Fundamentalists are adjusting demand. Trend traders use previous price changes, customers apply randomly for a share. In dynamic mode, dealers recalculate the hedge at the price of *previous* clearing, the current time to expiry and the volatility estimate known by the beginning of the minute.
3. **Clearing.** The movement of the $x_t$ log price is determined from the sum of applications. Each trade is executed at $S_t=S_{t-1}\exp(x_t)$. Buying $q$ shares increases the position by $q$ and decreases the money by $S_t q$. The volume of the auction is equal to half the sum of absolute executed orders - the same share is bought and sold simultaneously.
4. **Update.** For $x_t$, trend and variance estimates are updated for the next minute. The re-estimation delta does not use the future price.
5. **Closing.** After the last auction, the customer and the dealer are settled in money on the payment of $\max (S_T-K,0) $ per unit of call. All shares in the dealer’s hedge are closed by a two-sided transaction with the same customer at $S_T$. Border transactions do not add price movements and are not included in the minute volume of the auction. Cash balances, positions of other participants and estimates of volatility and trend are carried over to the next day.

## Equations

**Background applications.** Let $s=\ln S_{t-1}$, $x=\ln(S_t/S_{t-1})$, $\sigma_m$ be the calibrated minute scale. The $i$ fundamentalist shows the net demand curve in stocks

$$
q_i(x)=b_i-\lambda_i x,\qquad
b_i=\lambda_i\,[a_i(f_t-s)+u_i].
$$

The depth weights of $\lambda_i>0$ and the reaction parameters of $a_i$ vary among participants. Fixed corrections $u_i$ are centered by weights $\lambda_i$. They change the distribution of transactions among fundamentalists, but their total contribution to the clearing price is zero. The news is as $f_t=f_{t-1}+\sigma_m p_{b(t)}\,\varepsilon_t$, where $b(t)$ is the number of the half-hour window, $\varepsilon_t$ is the standard normal shock. The $p$ profile is based on historical intraday profiles **yield** SPY. Applying this form to unobservable news is a model assumption.

For the $\ell$ client, the background claim is $32\,z_{\ell,t}/\sqrt{20}$, where $z_{\ell,t}$ is the independent standard normal shock. A $j$ trend trader applies for $\tanh(m_{j,t-1}/\sigma_m)$ of shares. After clearing, updates the signal according to the rule $m_{j,t}=(1-\alpha_j)m_{j,t-1}+\alpha_j x_t$. Order marks follow from these rules, and option prices and the status of clients’ portfolios do not affect their background flow.

**The risk and the dealer's deal.** For call without dividends at zero rate

$$
w=\sigma_a\sqrt{\tau},\quad d_1=\frac{\ln(S/K)}w+\tfrac12w,\quad
C=S\Phi(d_1)-K\Phi(d_1-w),\quad
\Delta=\Phi(d_1),\quad \Gamma=\frac{\varphi(d_1)}{Sw}.
$$

$\Phi$ and $\varphi$ are the distribution function and density of the standard normal law. $\tau$ is measured in trading years. If $M$ minutes are left before expiry, $v$ is the variance of the minute yield, then $\tau=M/(252\cdot390)$, $\sigma_a=\sqrt{v\cdot252\cdot390}$ and $w=\sqrt{vM}$. At the beginning of the last minute, $M = $1. At $M = $0, the program uses the payout. The variance update after clearing is given by the formula $v_t=\max(0.97v_{t-1}+0.03x_t^2,\,(0.05\sigma_m)^2)$.

If $h_j$ is the actual number of shares of the dealer before the auction, his bid is dynamically $q^H_j=-n_j\Delta-h_j$. For example, the dealer sold a call for 100 shares, and the delta of one purchased call after the fall fell from 0.50 to 0.40. To upgrade the hedge from 50 to 40 shares, the dealer will sell 10. In control mode, the same procedure forms a hedge at the beginning of the day. All subsequent minute orders of the dealer are zero. After the first trading day, the price paths and variance estimates may vary, so the initial delta and the premium of the next ATM contract may differ slightly between scenarios. The size of the option position and the rule of opening it are the same.

**Reverse impact through auction.** We will indicate the total order of trend traders, customers and dealers through $Q_t$. The only solution of the equation $\sum_iq_i(x)+Q_t=0$ is

$$
x_t=\frac{\sum_i b_i+Q_t}{\sum_i\lambda_i},
\qquad \sum_i\lambda_i=\frac{100D}{\sigma_m}.
$$

$D$ is a relative depth multiplier. If the remaining bids are unchanged, the net purchase of 100 shares is added, the log price of this auction will shift by $\sigma_m/D$ relative to the original clearing. The depth determines the sensitivity of one auction. The magnitude and sign of the daily effect depend on the price path, delta, competing bids, and volatility estimates.

## Basic launch parameters

| Parameter | Value and units | Origins |
|---|---|---|
| The real series | SPY, full regular sessions 09:30–16:00 New York. Training 01.07-30.09.2022, 64 days. Check 03.10–30.12.2022, 62 days. Abbreviated session 25.11 deleted | Minute bars from [HistoricalData.net](https://historicaldata.net/stocks.html). Processing and SHA-256 in [description](../data/README.md) |
| Minute scale $\sigma_m$ | 0.0005252993, or 0.05253% per minute. $v_0=\sigma_m^2$ Initial annual equivalent of 16.47% | Selective standard deviation of the log-income of the training period. The source of delta in further auctions is the updated model EWMA |
| Profile $p_1,\ldots,p_{13}$ | 1,421 · 1,387 · 1,005 · 0,969 · 0,858 · 0,831 · 0,723 · 0,786 · 0,712 · 1,024 · 0,967 · 0,991 · 1,034 | The root of the average square of minute returns in each half-hour of training, divided by the root of the average square of 13 values. Rounded. Scaling only the news |
| The tail threshold SPY | 1- percentile −0.00136124. Separate diagnostic boundary $3\sigma_m=0.00157590$ | The first is calculated by training, the second is derived from the training scale. These indicators describe tails, the rules H1-H3 [protocol](PROTOCOL.md) |
| Time | Step 1 minute, 390 steps per day, 252 trading days per year. Four sessions (1560 Steps), drop the first. Windows for the effect of proximity to the expiry - minutes 270-329 and 330-389 | Trading grid and experiment design. Minute numbers start with 0 |
| Initial state | $S_0=\exp(f_0)=$100, 1,000,000 money and 0 shares for each of the 100 participants, initial trend signals are zero | Normation and model assumption. Allowed to borrow money, short and fractional positions |
| Composition and depth | 40 fundamentalists, 20 trend traders, 20 customers, 20 dealers. $D = $1 in the base market. Check 0.50 · 0.75 · 1 · 1.50 · 2. Background flow unit $B = $100 of shares | Design. The absolute depth of the historic order book and the proportion of the SPY groups were not assessed |
| Fundamentalist Parameters | $\lambda_i=(BD/\sigma_m)k_i/40$. $k_i$ from 0.7 to 1.3, $a_i$ from 0.55 to 0.95, $u_i$ before centering from −0.35 to +0.35 minute scale | Uniform grids of 40 values by design. $a_i$ determines the impact of the gap with the fundamental price |
| Trend streams and customers | $\alpha_j = 2/(1+L_j)$, $L_j$ from 3 to 30 minutes evenly for 20 traders. The maximum total module of a unidirectional trend order is 20 shares. Standard deviation of total customer flow of 32 shares per minute | Assumptions of background noise and feedback structure |
| Options | European call, one new ATM-strike every day. Payment in cash. Rate and dividend 0. Aggregate position of dealers −650 or +650 conventional units, weight $k_j/20$ at $k_j$ from 0.5 before 1.5 uniformly | Appraisal rules from Black & Scholes. Position size, sign, zero rate and distribution are scenarios. Individual dealer positions in SPY are not observed |
| rebalancing and risk assessment | Recalculate once per minute or keep the original hedge until closing. EWMA 0.97, minimum minute standard deviation 0.05 from $\sigma_m$ | Design parameters. Gamma variability arises from price, time and current variance estimate |
| Repeats | 64 independent seed, 20261122–20261185. At 21 independent standard normal shocks per minute (1 total news, 20 client). Inside seed shocks common to all scenarios | Couple design, detailed in [protocol](PROTOCOL.md) |

## What can and can not be derived from the simulation

- In mode **v1** Dealers and customers do not have an option. In **v2** The option is paid and exercised, the hedge within the session is fixed. The identity of v1 and v2 returns on the same shocks follows from the non-auction opening and closing hedge. **v3** Adds minute dealer deals. Comparison of v3 dynamic with v3 frozen highlights the effect of repeated auction transactions within the model.
- Clearing assumes continuous linear demand curves with unlimited capacity at a suitable price. The model excludes queue, spread, individual transactions by order book levels, partial execution, trading stops, commissions and margin liquidations. We measure the impact on the single auction price. Depth is the tilt parameter, not the number of shares on the best quote.
- The loan and short positions are free, the agent’s capital does not limit new applications. Positive and negative gamma-scenarios correspond to opposite positions. The entire economy, including customers, has zero options. Demand from the client to buy or sell options is set by scenarios and is not inferred from his preferences.
- The SPY parameters set the scale and intraday pattern of external shocks. The model reproduces only those properties of quotations that are confirmed by an independent comparison of runs with a delayed period. The similarity of the half-hour seasonality is partially provided by the design. Exposure, impact price and portfolios of real dealers are not identified from this data.
- For expiry in money, a call may have delta of about 1 and outside of money about 0. A sharp increase in gamma by the end of the day is expected near strike. Going far from strike reduces the hedging flow. Therefore, increasing the effect in the last hour requires a separate check.

In the deferred period, the average daily realized volatility of SPY was 1.078%, in the non-option model - 0.929%. In both rows, the neighboring yield modules are positively correlated, but in the model this relationship is weaker (0.060 vs. 0.236). Excessive excess of one-minute returns in the base is 0.41 against 17.22 for SPY. For predictions of the real frequency of major falls, such a base significantly underestimates tails. [Comparison of uniform formulas](../results/market_comparison.csv)

Options valuation theory should be [Black & Scholes](https://doi.org/10.1086/260062). Study [Buis et al.](https://doi.org/10.1016/j.jedc.2024.104880) It is a scientific analogue of the interaction of hedgers with the market. [Cont, Kukanov & Stoikov](https://arxiv.org/abs/1011.6402) provide an empirical basis for checking the dependence of price impact on depth. The analysis of external implementations, their licenses and differences from our auction is in the following pages: [source-view](SOURCES.md).
