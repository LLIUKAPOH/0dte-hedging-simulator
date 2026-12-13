# Independent Quarter for v4 verification

**SPY, January-March 2023.** The first calendar quarter after the v3 archive was completed was chosen based on the minute history before the metrics of that quarter were calculated. All 62 regular sessions are used, from January 3 to March 31 inclusive. 24,180 unique minutes were tested. Not a single trading day is excluded from the sample. Other quarters were not selected based on their results.

## Source

- The source of the deals is Polygon.io (now Massive), minute aggregates of U.S. stocks. Public Research Archives - [Ascensao, Intraday momentum strategy](https://github.com/Ascensao/Intraday-momentum-strategy/tree/5a9e956994d1ca9ef16e5e0ae6af4ce4e04e87eb). It's a secondary distribution of bars, not an independent check of every tick by exchanges.
- [Script for obtaining the original CSV](https://github.com/Ascensao/Intraday-momentum-strategy/blob/5a9e956994d1ca9ef16e5e0ae6af4ce4e04e87eb/download_market_data.py) indicates the ticker SPY, endpoint minute aggregates, `adjusted=false`Converting time stamps from UTC to America/New_York and selecting the minutes from 09:30–15:59 on the start time of the bar. There is no separate ticker column in the CSV; the identification is tied to the source, the unloading name, and the hash. This is the SPY ETF, not the numerical value of the SPX index.
- Audit and SHA-256 files are attached to `new_period_manifest.json`. The hash is verified and matches the object identifier in [Git LFS pointer](https://raw.githubusercontent.com/Ascensao/Intraday-momentum-strategy/5a9e956994d1ca9ef16e5e0ae6af4ce4e04e87eb/spy_intra_data.csv).
- For this archive, a free license for further distribution of the original market series has not been confirmed. OHLC and minute returns are not committed or included in the package. The hash, method of obtaining and aggregated results can be checked separately.

## Reproduction

From the root of the project: `python v4-daily/support/new_period.py` surrounded by NumPy. From the v4-daily catalog: `from support.new_period import load_holdout; panel, dates = load_holdout()`. When you first run a 35.4 MB file, it is loaded into a local ignored cache `v4-daily/data/.cache/`. Owners of the same copy can put it there as `polygon_spy_intraday.csv`. The bootloader checks the fixed byte size and SHA-256, the composition of trading dates, OHLC, no duplicates and exactly 390 minutes in each session. Only the cover is displayed on the screen.

The first observation of the day is $\log(C_0/O_0)$, followed by $\log(C_t/C_{t-1})$. We exclude night movements, so changes between closing and opening, including dividend gaps, are not carried over into returns. No swapping passes or removing extreme minutes. Coverage control includes daylight saving time and no trading on January 2 and 16, February 20, 2023.

Training uses a different time frame and a different bar provider (HistoricalData.net, 2022). Although the ticker, frequency, and determination of return are the same, there may be differences in the filters of source transactions. From this quarterly sample, it is impossible to evaluate dealer positions and the depth of the order book.
