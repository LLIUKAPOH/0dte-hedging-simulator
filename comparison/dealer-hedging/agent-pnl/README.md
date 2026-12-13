# Who makes money in v5?

Daily P&L is the change in cash plus marked-to-market shares from just before the opening contract to just after settlement. Both valuations include positions carried over from the previous day. We report model currency units per session. Each agent starts with one million and the initial share price is 100.

The [schedule comparison](schedules/README.md) extends the analysis to 5- and 15-minute hedging.

## Baseline comparison

At 1× depth, dealers hedge every minute. The table reports mean daily P&L per agent with the group total in parentheses.

| Group | Negative gamma | Positive gamma |
|---|---:|---:|
| 40 Fundamentalists | +6.27 (+250.86) | +6.21 (+248.40) |
| 20 chartists | +0.13 (+2.68) | +1.05 (+21.06) |
| 20 clients | −10.29 (−205.80) | −8.11 (−162.17) |
| 20 dealers | −2.39 (−47.74) | −5.36 (−107.30) |

Under both gamma signs, pointwise 95% intervals for mean group P&L lie above zero for fundamentalists and below zero for clients and dealers. Both chartist intervals include zero. We average three measured days after warm-up within each of 256 seeds. The intervals are descriptive.

**Fundamentalist response.** The 20 slower agents averaged +13.41 each under negative gamma versus −0.86 for the 20 faster agents. Under positive gamma they averaged +12.55 and −0.13. Paired intervals for fast minus slow were [−80.59, +52.05] and [−79.14, +53.79]. Agents differ simultaneously in response to the existing gap, order weight and valuation bias. Inventories accumulated since warm-up also affect P&L. These comparisons cannot isolate response speed.

**Chartist memory.** The 20 exponential moving average periods span 3 to 30 minutes at even intervals. Under negative gamma, mean daily P&L per agent was −0.31 for the faster half and +0.58 for the slower half. The paired difference was −0.89 [−1.34, −0.44]. Under positive gamma, means were +0.95 and +1.15, a difference of −0.20 [−0.63, +0.23]. See `individual.csv` for estimates and intervals by period.

**Clients.** Clients submit random stock orders and trade directly with dealers at the open and settlement. Random trading contributed −190.84 and −189.88 to group P&L under negative and positive dealer gamma, respectively. Options, direct stock transfers and subsequent revaluation contributed −14.96 and +27.71. Client options offset dealer positions, but dealers hedge in the general auction. Total client and dealer P&L can therefore differ in magnitude. Without options, clients earned −190.11, fundamentalists +177.94, chartists +12.17 and dealers 0.

**Dealers.** Under negative gamma, options contributed +29.93 and shares −77.67. Under positive gamma, the contributions were −58.36 and −48.93. Switching from a fixed hedge to minute hedging reduced mean group P&L by 59.90 and 95.13, respectively. Root mean square daily P&L fell from 222.30 to 118.89 and 187.64, respectively. RMS reflects both mean and dispersion. Dealers earn no option markup, spread or hedging fee. Their position sizes vary threefold, but all trade the same series at the same times.

**Accounting checks.** Auction trades and transfers at session boundaries are self-financing. Daily cash and equity P&L matched minute revaluation of existing holdings plus option cash flows. We checked both client components separately. Across 9,984 measured sessions, total daily P&L differed from zero by at most 3.02 × 10⁻⁸. Conservation verifies the accounts. Assessing fairness would require objectives and risk costs. Fundamentalists observe a value signal, clients trade mechanically, dealers follow a set rule and borrowing and short sales are unrestricted. We did not calibrate group profits to real markets. [Menkveld, 2013](https://www.sciencedirect.com/science/article/pii/S1386418113000281) describes a market maker whose spread revenue covered inventory losses. This auction lacks that revenue source.

## Files and reproduction

- [Plan](PLAN.md), [accounting](market_accounting.py), [simulation](run.py), [analysis](summarize.py). We added account snapshots and independent checks to the v5 settlement rules. For two seeds in each of 13 regimes we matched all original v5 outputs exactly. For every seed and day, aggregate dealer results matched `dealer_pnl`.
- [Groups](groups.csv), [agents](individual.csv), [paired differences](paired.csv), [P&L components](components.csv). `active=1` means minute hedging, `active=0` a fixed hedge and `gamma=0` the option-free control. Clients hold the opposite option position to dealers. Agent IDs start at 1 within each group.
- [Daily results](daily.npz). The axes of `agent_pnl` are configuration, seed, measured day and agent. The archive lists configurations (depth, gamma, active) and seeds. Indices 0–39 are fundamentalists, 40–59 chartists, 60–79 clients and 80–99 dealers. `client_noise_pnl` isolates random trading by the 20 clients. `dealer_option_pnl` records aggregate dealer option P&L.
- Activate the v5 environment. From the project root run `python comparison/dealer-hedging/agent-pnl/run.py` followed by `python comparison/dealer-hedging/agent-pnl/summarize.py`.
