# Does second-level sampling improve daily SPY RV estimates?

The five sessions support retaining minute auctions in v5 and averaging RV over all available minute offsets at several sampling intervals. They measure sensitivity to sampling on a given price path. Identifying how quickly a trade affects prices and reverses requires intraminute observations, execution times and a counterfactual price model.

## Data

The public LEAN sample provides both second-level SPY quotes and trades on five dates, October 7–11, 2013. On first use, ten archives (1,987,198 bytes) are cached under `finmath-spy/quantconnect/` in `XDG_CACHE_HOME` (default `~/.cache`). The source list gives the SHA-256 of each archive. The project’s existing loader supplies the 2023 data. [sources.csv](sources.csv) · [Source archive](https://github.com/QuantConnect/Lean/tree/2b0fd2e6078575fcfd70d4d5b2ff91342f37953c/Data/equity/usa/second/spy) · [Format](https://github.com/QuantConnect/Lean/blob/master/Data/equity/readme.md) · [Rules for the construction of bars](https://www.quantconnect.com/docs/v2/writing-algorithms/securities/asset-classes/us-equity/data-preparation)

Each of the 5 sessions covers 09:30–16:00 New York time, or 23,400 seconds. We use the first trade bar’s open and each completed bar’s close. For quotes, we use bid–ask midpoints at the same times. Missing seconds carry forward the last available intraday price. Among 117,000 seconds, 113,520 have quote bars and 86,869 have trade bars. The daily median closing spread was $0.01. Price levels, consolidation rules and market conditions reflect that historical period.

## Measurement

Daily RV (%) equals 100 times the square root of summed squared intraday log returns. All grids include the open and close, so boundary blocks can be short. [daily.csv](daily.csv) reports RV from the open, averages across second and whole-minute offsets and daily extremes. Below one minute, the only whole-minute offset is zero. [coverage.csv](coverage.csv) reports bar coverage and second-return autocorrelation. [minute_2023.csv](minute_2023.csv) covers the 61 full Q2 2023 sessions using minute trade data. Each day counts once. Days and offsets do not provide independent replications of the hedging test.

| Sampling interval | Mean daily midquote RV, % | Mean daily trade RV, % |
|---|---:|---:|
| 1 second | 0.638 | 0.914 |
| 5 seconds | 0.625 | 0.696 |
| 30 seconds | 0.603 | 0.621 |
| 1 minute | 0.599 | 0.610 |
| 3 minutes | 0.602 | 0.608 |
| 5 minutes | 0.608 | 0.614 |

We average all second offsets within each day, then average the five days. On October 8 at 15:03:04 the trade bar close jumped from $165.99 to $167.51 and returned to $165.99 a second later. The midquote stayed near $165.985. Those two moves accounted for about 68% of that day’s squared one-second trade returns. The original tick flagged $167.51 as an average-price trade. Across the other four sessions, mean one-second RV was 0.752% for trades and 0.612% for quotes.

At intervals of 3, 5 and 15 minutes, the mean absolute difference in midquote RV between whole-minute and all second offsets was 0.0069, 0.0038 and 0.0010 pp. The maxima were 0.0128, 0.0080 and 0.0020 pp. At one minute the mean gap between the open grid and all 60 offsets was 0.0111 pp. For the 61 sessions in 2023, the absolute gap between five-minute RV from the open and its five-offset average exceeded 0.01 pp in 50 sessions. The median gap was 0.0249 pp.

The 0.01 pp benchmark here refers to daily RV on a single price path. In v5 it refers to the paired difference between hedging regimes. SPY data alone cannot reveal the sign of that difference.

## Reproduction

Activate the v5 environment and run `python comparison/SPY-market-data/spy-second-pilot/analyze.py` from the project root. The script downloads missing archives and checks their SHA-256 hashes.
