# Price Impact of Hedging in V5

Single sample No 48000000–48000255 It connects three sets of results. All prices and RVs are taken from the minute market v5 for the same shocks. Depths, gamma signs, and schedule dates match keys between tables.

| Question | Consolidated results | Data on scenarios |
|---|---|---|
| How has the daytime RV changed? | [4×4 vs. fixed hedge](../../hedge-frequency-and-rv/h3-schedule-grid-replication/summary.csv) and [comparison](../../hedge-frequency-and-rv/h3-schedule-grid-replication/direct.csv). The main score is clock=pooled, sensitivity is open. Values in pp | [Five paired RVs for each combination](../../hedge-frequency-and-rv/h3-schedule-grid-replication/pairs.csv) |
| How far has the price gone from a fixed hedge trajectory? | [320 combinations](path_summary.csv). Keys gamma, depth, hedge. Average absolute and iconic distances as a percentage of price. | [Days and averages by scenarios](path_raw.csv) |
| How far will the price go after the updates stop right now? | [5120 points](freeze_summary.csv). Keys depth, gamma, hedge, horizon. Horizons are 1 to 16 minutes. | [Two Arrays by Scenario and Horizon](freeze_seeds.npz) |

The step of measuring the RV and the shift of its grid changes only the first metric. A fixed hedge from the opening of each session is used to compare daily prices. In the local branch, control keeps the position from an active market at the fork-minute. In both definitions, we ration the price of the corresponding control at the same time.

Methods, intervals, checks and playback commands are given in [pairing](README-path.md) and [localization](README-freeze.md). Final [replication of H1–H3](../../hypothesis-checks/h3-rv-report-check/README.md) It's also using this sample.

In [Laptop "Promotion, option and hedge"] (Stock,%20option%20and%20hedge.ipynb) You can track the price of the share, the cost of the call and the position of the dealers in one session.
