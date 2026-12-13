# Price impact of hedging in v5

Three analyses use seeds 48000000–48000255 and the same shocks in the v5 minute market. Use depth, gamma sign and hedge schedule to match records across tables.

| Question | Summary | Scenario data |
|---|---|---|
| How does daily RV change? | [4×4 grid versus a fixed hedge](../../hedge-frequency-and-rv/h3-schedule-grid-replication/summary.csv) and [direct comparisons](../../hedge-frequency-and-rv/h3-schedule-grid-replication/direct.csv). The main analysis uses `clock=pooled` and the sensitivity check uses `open`. Differences are in pp. | [Five paired RV values per combination](../../hedge-frequency-and-rv/h3-schedule-grid-replication/pairs.csv) |
| How far does the price diverge from the fixed-hedge path? | [320 combinations](path_summary.csv) of gamma, depth and hedge interval. Mean absolute and signed gaps are percentages of price. | [Daily and scenario means](path_raw.csv) |
| What happens when dealers pause hedging? | [5,120 points](freeze_summary.csv) indexed by depth, gamma, hedge interval and horizon (1 to 16 minutes). | [Two arrays by scenario and horizon](freeze_seeds.npz) |

Only daily RV depends on sampling interval and offset. For full paths the control holds the opening hedge. For local comparisons it holds the active position at the branching minute. Both price gaps use the contemporaneous control price as the denominator.

See the [full-path study](README-path.md) and [local pause study](README-freeze.md) for methods, intervals, checks and commands. The [H1–H3 replication](../../hypothesis-checks/h3-rv-report-check/README.md) also uses this sample.

The [notebook](Stock,%20option%20and%20hedge.ipynb) tracks the stock price, call value and dealer holdings over one session.
