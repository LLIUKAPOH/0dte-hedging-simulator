# Does the second grid give an advantage to the daytime RV SPY?

For a basic schedule comparison, v5 makes sense to save the minute auction and measure RV in a few steps with all the minute shifts available. Five empirical sessions allow you to assess the sensitivity of the meter on a given price path. To check the speed of exposure and reversal of a particular transaction, intra-minute observations, a schedule of execution and a model of the counterfactual path are needed.

## Data data

Taken all five dates for which the public sample LEAN simultaneously have second quotes and trades SPY, 7-11 October 2013. Archives (1,987,198 bytes) are stored in a user cache at startup `finmath-spy/quantconnect/` (Basic directory is defined by `XDG_CACHE_HOME`by default `~/.cache`). In [sources.csv](sources.csv) The names and SHA-256 of the ten archives were recorded. The data for 2023 is read by the previously verified project module. [Source archive](https://github.com/QuantConnect/Lean/tree/2b0fd2e6078575fcfd70d4d5b2ff91342f37953c/Data/equity/usa/second/spy) · [Format](https://github.com/QuantConnect/Lean/blob/master/Data/equity/readme.md) · [Rules for the construction of bars](https://www.quantconnect.com/docs/v2/writing-algorithms/securities/asset-classes/us-equity/data-preparation)

In each of the 5 sessions, analyze 09:30-16:00 New York time, 23,400 seconds. For trades, we use the open first second and the close of each completed bar. For quotes, take the half sum of bid and ask according to the same rule. In seconds without a line, transfer the last available price within the day. Out of 117,000 seconds, the quotation is given at 113,520, the trading bar at 86 869. The median spread of closing quotation bars every day is $0.01. Price levels, consolidation rules, and trading conditions all apply to that time.

## What measured

The daily RV in percent is equal to 100 × the root of the sum of squares of intraday log returns. All grids include the beginning and end of the session. The first and last blocks may be shorter than the nominal step. [daily.csv](daily.csv) contains the RV from the opening, the average RV for all second shifts, the phase average, multiples of the minute, and the extreme values for the day. With a step of less than a minute from multiples of a minute of displacement, only zero is available. [coverage.csv](coverage.csv) contains the coverage of the initial bars and the autocorrelation of the second returns. [minute_2023.csv](minute_2023.csv) contains the results for the 61 full session of the second quarter of 2023 according to minute data of the project transactions. Each day is counted once; days and phases are not used as independent replications of the hedge performance test.

| Price step | Average daily RV by quotation, % | On the deal, % |
|---|---:|---:|
| 1st | 0,638 | 0,914 |
| 5 | 0,625 | 0,696 |
| 30 | 0,603 | 0,621 |
| 1 minute | 0,599 | 0,610 |
| 3 minutes | 0,602 | 0,608 |
| 5 minutes | 0,608 | 0,614 |

For this table, first average the RV over all the second phases in the day, then five days. on October 8 at 15:03:04, the closing price of the trading bar went from $165.99 to $167.51 and returned to $165.99 the next second. The quote remained about $165,985. These two movements yielded about 68% of the sum of the squares of the second returns of trades per day. In the original tick, the record of $167.51 has the sign of a trade at an average price. Over the remaining four sessions, the average one-second RV was 0.752% on trades and 0.612% on quotes.

For RV mid-quotes, the average absolute difference between the averaging over minute phases and over all second phases was 0.0069 / 0.0038 / 0.0010 pp for steps 3/5 / 15 minutes. Maximums for five days - 0.0128 / 0.0080 / 0.0020 pp At 1 minute, the average difference between the countdown from the opening and all 60 second phases was 0.0111 pp. At the 61 sessions of 2023, the absolute difference between the five-minute RV and its opening average in five-minute phases exceeded 0.01 pp in 50 sessions; the median difference was 0.0249 pp.

Here, 0.01 pp serves as a benchmark for scale. Numbers describe the daily RV level on a single price path. In the v5 experiments, the same numerical reference point refers to the pair difference between the two hedging regimes. According to SPY data, it is impossible to determine the sign of this pair difference.

## Reproduction

From the root of the project, execute `v5/.venv/bin/python comparison/SPY-market-data/spy-second-pilot/analyze.py`. If necessary, the script downloads the attached archives and compares them with SHA-256.
