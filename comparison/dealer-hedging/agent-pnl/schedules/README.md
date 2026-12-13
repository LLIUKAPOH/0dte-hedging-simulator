# Daily P&L under 5- and 15-minute hedging

At depth 1×, dealers earn higher mean P&L with 15-minute hedging and experience less daily dispersion with 5-minute hedging. P&L measures changes in cash and marked-to-market shares after option settlement, in model currency per day. Each pair shares shocks, memory windows and position sizes. We average the three measured days after warm-up within each of 256 seeds.

| Dealer gamma | Mean group P&L, 5 → 15 min | Daily standard deviation, 5 → 15 min | Paired gain at 15 min, pointwise 95% CI |
|---|---:|---:|---:|
| Negative | −34.02 → −28.75 | 100.37 → 108.78 | +5.27 [1.78; 8.77] |
| Positive | −58.00 → −52.91 | 96.93 → 101.57 | +5.09 [2.59; 7.59] |

At depth 0.5×, mean P&L changes sign under negative gamma (−4.77 → +10.03). Under positive gamma the 15-minute schedule produces a smaller mean loss and slightly less dispersion. The comparison of daily standard deviations is descriptive.

## Other agents at 1×

The slower half of fundamentalists averaged about +13 daily per agent versus roughly −2 for the faster half. Paired intervals were wide and included zero. Order size and valuation bias also vary with response speed. Under negative dealer gamma, longer-memory chartists outperformed shorter-memory chartists by 0.68 at 5 minutes and 0.55 at 15 minutes. Under positive gamma the differences were +0.40 and +0.51. The first interval includes zero and the second starts at +0.07. These comparisons are descriptive. Clients’ random orders contributed about −190 in group P&L in all four cases.

[Plan](PLAN.md) · [Groups](groups.csv) · [All agents with their parameters](individual.csv) · [Within-group comparisons](paired.csv) · [Paired schedule differences](direct.csv) · [Client and dealer P&L components](components.csv) · [Daily portfolios](daily.npz).

Activate the v5 environment and run `python comparison/dealer-hedging/agent-pnl/schedules/check_schedules.py` from the project root. Use the daily baseline panel in the parent directory. Each configuration records depth, gamma and hedge interval. Zero denotes a fixed hedge. In `direct.csv` differences are first minus second. Three depths, two signs and four schedules (including the original 0 and 1) give 24 configurations. For two seeds per new configuration all outputs matched the schedule engine exactly. The absolute sum of daily P&L across 100 agents never exceeded 3.06 × 10⁻⁸.
