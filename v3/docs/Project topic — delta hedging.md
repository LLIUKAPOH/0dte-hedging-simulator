# How Market Depth Affects the Effect of Delta Hedging Options on the Day of Exiry

We build one agent market and check under which conditions the transactions of option dealers increase price fluctuations, and under which they smooth out. The main result is an assessment of whether, **How much intraday volatility changes due to hedging** different depths of the market.

## 1. Why does the dealer trade stocks?

The dealer sold a call option for 100 shares. Call gives the buyer the right to buy shares at a fixed price $K$ - strike. If the stock rises in price, call usually also rises in price, and the dealer as a seller bears a loss on the option position.

**delta** It shows the sensitivity of the option price to a small change in the price of the stock. At delta call 0.50 buyer 100 shares have a sensitivity similar to the position in +50 stock and the seller in −50. The dealer buys 50 shares to make the total delta close to zero. This **delta-hedging**.

Let’s say the stock fell in price and delta call fell from 0.50 to 0.40.

| Dealer position | hedge | hedge | Action |
|---|---:|---:|---|
| Sold the call | +50 shares | +40 shares | Selling 10 in a falling market |
| Bought a call | −50 share | −40 share | Buying 10 in a falling market |

In the first case, the dealer adds sales to the fall, in the second creates counter demand. The rule is the same: zero delta. The direction of the transaction depends on the mark of the option position.

## 2. Formulas

$S$ is the share price, $K$ is the strike, $\tau$ is the time to expiry in years, $\sigma$ is the annual volatility, $r$ is the annual risk-free rate. For the European option per share without dividends in the Black-Scholes model:

$$
d_1=\frac{\ln(S/K)+(r+\sigma^2/2)\tau}{\sigma\sqrt{\tau}},\qquad
\Delta_{\rm call}=\Phi(d_1),\qquad
\Delta_{\rm put}=\Phi(d_1)-1.
$$

$\Phi$ is the distribution function of the standard normal quantity, $\varphi$ is its density. **Gamma** It shows how the delta changes when the price moves:

$$
\Gamma=\frac{\partial\Delta}{\partial S}
=\frac{\varphi(d_1)}{S\sigma\sqrt{\tau}}.
$$

The purchased ordinary call and putus gamma positive, the sold - negative. It's important to the market **gamma dealership**Buying and selling positions can be compensated even with a large turnover. [An example of the Cboe data](https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options/)

If $n_j$ is the number of contracts with the position mark, and $m_j$ is the number of shares in the contract, then the delta and gamma of the option portfolio are:

$$
\Delta_{\rm opt}=\sum_j n_jm_j\Delta_j,\qquad
\Gamma_{\rm opt}=\sum_j n_jm_j\Gamma_j.
$$

**Formula of application** Transfers the risk of the dealer into a specific transaction:

$$
q_t=-\Delta_{{\rm opt},t}-h_t.
$$

Here $-\Delta_{{{\rm opt},t}$ is how many shares you need to hold for a hedge, $h_t$ is how much you already have. At $q_t>0$, the dealer buys, at $q_t<0$ sells. For a small change in price $\Delta S$, all other things being equal, the target hedge changes by approximately $-\Gamma_{\rm opt}\Delta S$.

## 3. Why 0DTE and what does the depth of the market have to do with it

**0DTE** This means that the option expires today. When the price is close to strike and there is little time before expiry, even a small movement of a stock can noticeably change delta. Then the dealer has to change the hedge. In the expiry itself, we use a contract payout, for example $100 max (S_T-K,0) $ for a call for 100 shares.

**Depth of market** - the volume of counter applications near the current price. If you are willing to buy 1,000 shares next to this price, the sale of such a package will slightly shift the execution price. If you are willing to buy only 100, you will need buyers at lower prices to sell the balance.

**Research question:** How much more does the same hedging strategy change volatility when there are few counter bids? The direction of the application follows from the formulas, and the size of the market effect depends on the transactions of other participants. [Study of the impact of hedging on volatility](https://doi.org/10.1016/j.jimonfin.2022.102627)

## 4. How does a general simulator work?

There are four types of agents in the model: fundamentalists buy when they think a stock is cheap; trend traders trade in the direction of a recent move; customers buy and sell options; dealers take the opposite side and hedge the position with stocks.

Every step of the way:

1. According to the known yields at this time, we estimate the current volatility and update the time to expiry.
2. After the customer transactions, the dealer recalculates the delta portfolio and applies for $q_t$. The remaining participants submit their applications for the action.
3. The auction matches the bids. Executed transactions determine the new price, cash balances and actual positions.
4. We record the price, depth of the market, gamma dealers and the completed volume of the hedge. In the next step, the new price again affects the delta.

For calibration, choose a real asset and an intraday price range. We estimate the parameters and check whether the model reproduces at least one property of real returns. If the dealers’ positions are not known, the positive and negative gamma are set as experimental scenarios.

## 5. What we compare and how we measure the effect

Take five depth levels. Each run the same simulator in two modes. Options trading rules, initial positions and initial hedging procedure are the same. After that, in one mode, dealers update the hedge, in another they retain the initial position in the shares.

Minute logarithmic return and realized volatility per day:

$$
r_t=\ln(S_t/S_{t-1}),\qquad
V=\sqrt{\sum_{t\,\in\,\text{day}}r_t^2}
$$

If the run takes several days, take the average daily volatility after the warm-up period. For the depth of $D$, we compare the averages by runs:

$$
E(D)=\overline V_{\text{update hedge},D}
-\overline V_{\text{fix hedge},D}.
$$

For example, at 1.4% vs. 1.1%, the effect is equal **+0.3 percentage point**. The main graph shows $E(D)$ and the confidence interval for each depth level. Comparing modes at the same depth takes into account that depth itself affects volatility.

| The hypothesis | What we check |
|---|---|
| Basic | With negative gamma, the hedge update effect is greater in the shallow market: $E(D_{\rm low})-E(D_{\rm high})>0$. |
| Auxiliary 1 | With positive gamma and base depth, the hedge update smooths the fluctuations: $E(D)<0$. |
| Auxiliary 2 | With negative gamma and shallow depth, the hedge update increases the proportion of sharp minute drops. The threshold is determined in advance, for example, by the first percentile of the minute returns of a real asset. |

Prior to launches, we record metrics, null and alternative hypotheses, tests and the level of significance. For the main hypothesis, regression with the interaction of depth and the hedging regime is suitable, for auxiliary ones, a comparison of indicators between runs is suitable. A minimum is required for each configuration **30 independent runs**. One run gives one observation for the test.

The result is the sign, magnitude and uncertainty of the effect in our model, including for configurations where the effect was close to zero.
