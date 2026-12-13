# Who makes money in v5?

We calculate the change in the value of the portfolio from the opening before the daily contract to the closing after settlements on it. The value of the portfolio is equal to money plus shares at one market price. Stocks carried over from yesterday are included in both valuations. A unit is a model unit of currency per session. All initially have a million, starting price of 100 shares.

Continue with the update of the hedge every 5 and 15 minutes and direct comparison of schedules [single-check](schedules/README.md).

## Main slice

Depth 1×, Dealers are hedging every minute. The average daily P&L per participant, in brackets, is the average total P&L of his group.

| Group | Negative gamma | Positive gamma |
|---|---:|---:|
| 40 Fundamentalists | +6,27 (+250,86) | +6,21 (+248,40) |
| 20 chartists | +0,13 (+2,68) | +1,05 (+21,06) |
| 20 clients | −10,29 (−205,80) | −8,11 (−162,17) |
| 20 dealers | −2,39 (−47,74) | −5,36 (−107,30) |

With two signs, individual 95% intervals of the average group P&L fundamentalists are completely above zero, customers and dealers are lower. For chartists, both intervals capture zero. 256 seed averages were calculated for every three days measured after heating. The intervals are descriptive.

**Fundamentalist reaction.** With negative gamma y 20 slower-on average +13.41 for the participant, 20 fast −0.86; positively +12.55 and −0.13. Paired differences "fast minus slow" have wide intervals [−80,59; +52,05] and [−79,14; +53,79]. With the participant number in the code, the response to the old gap, the weight of his applications and the constant bias of the score change simultaneously. Yields also depend on stock stocks that have accumulated since the day of warming up. It is impossible to rank the speed on this cut.

**Memory chartists.** In the original model, 20 evenly spaced periods of the exponential average of 3 to 30 minutes. With a negative gamma, the average daily P&L per participant in the fast half −0.31, slow +0.58. Pair difference −0.89 [−1,34; −0,44]. With a positive gamma +0.95 and +1.15; difference −0.20 [−0,63; +0,23]. Results and intervals of all 20 individual periods are contained in individual.csv.

**Clients.** They take into account their random deals with shares and the fact that they are counterparties of dealers when issuing an option and settling at the close. Random trading separately gave −190.84/−189.88 per group (minus/plus gamma dealers). Option together with the border transfers of shares and subsequent re-estimation −14.96 / +27.71. The client’s position on options is mirrored by the dealership; within the day, the dealer’s hedge is executed in the general auction. Because of this, the total customer result is not required to equal the loss of dealers with a reverse sign. In control without options, random flow has given −190.11 group, fundamentalist +177.94, chartist +12.17, dealership 0.

**Dealers.** With a negative gamma, the optional part gave +29.93, stock −77.67; positively −58.36 and −48.93. In the transition from fixed to minute hedge, the average P&L group fell by 59.90 and 95.13, respectively. At the same time, the average square size of the daily P&L decreased from 222.30 to 118.89 and 187.64, respectively. The RMS indicator includes the average and the spread. The model does not have a dealer premium to the option premium, spread and compensation for the provision of hedge. The sizes of dealer positions vary threefold, all trade the same series in the same minutes.

**What the test says.** Auctions and border transactions are self-financing. P&L daily cash and stock amounts are matched against minute-by-minute re-estimation of old positions plus option cash flow; client portfolio movements are also matched against two independent components. Maximum absolute deviation of the total daily amount from zero — 3.02 × 10⁻⁸ everywhere 9984 measured sessions. Saving money shows the correctness of accounting. A meaningful assessment of fairness would require participants’ goals and the cost of risk. In v5, fundamentalists have a fundamental value signal, customers trade mechanically, dealers follow a predetermined rule, short sales and loans are allowed without limit. Comparisons with real profits by type of participants were not separately calibrated. In the empirical example of a market maker, trading revenue on the spread covered losses from changes in the value of inventories. This is an example of a real source of income that is not available in our auction. [Menkveld, 2013](https://www.sciencedirect.com/science/article/pii/S1386418113000281).

## Files and launch

- [Plan](PLAN.md), [P&L-based](market_accounting.py), [run](run.py), [processing](summarize.py). Settlement rules have been moved from frozen v5, with invoice pictures and independent reconciliations added. In each of the 13 modes on the two seed, all the original outputs are precisely checked against v5, on all seed and days the sum of dealer results is checked with the regular dealer_pnl.
- [Groups](groups.csv), [participant](individual.csv), [pairing](paired.csv), [p&l](components.csv). active=1 - minute-by-minute hedge, active=0 - fixed; gamma=0 - control without options. In a group of clients, the option position mark is opposite to the specified gamma dealer sign. The order id starts with 1 within each group.
- [Daytime results](daily.npz). Agent_pnl axes: configuration, seed, measured day, participant. The order of configurations (deep, gamma, active) and seed within the archive. Fundamentalists occupy the indices 0-39, chartists 40-59, clients 60-79 and dealers 80-99. client_noise_pnl gives separately the results of random trading of 20 clients; dealer_option_pnl - the total result on options.
- From the root of the project consistently run `.venv/bin/python comparison/dealer-hedging/agent-pnl/run.py` and `.venv/bin/python comparison/dealer-hedging/agent-pnl/summarize.py`.
