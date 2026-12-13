# What can be checked on SPY trades and quotes

**The causal H1–H3 market remains open.** In the open sample of the exchange, it was possible to compare real purchases and sales of option market makers with the SPY price. Two cuts in one day give a stream of contracts of the same site. To evaluate the gamma mark of the entire position, you need balances for each strike at the beginning of the day, trading on other platforms and gamma options. A trajectory with the same news and a frozen hedge on the exchange is also unavailable.

## Exchange example with a known party to the transaction

Both Cboe C1 slices for March 28, 2025, all SPY lines with expiry on that day. "Buy minus sale" - volume in the market maker category contracts from the beginning of the day, separate from the broker-dealer category. The RV in the last column is counted from the next five minute SPY returns starting at the end of the slice. Slices are tied to market time, without checking for file delivery delays to customers. [Sample of Cboe](https://datashop.cboe.com/download/sample/218) · [Site specification and coverage](https://datashop.cboe.com/cboe-options-open-close-volume-summary) · [Minute OHLC SPY and Origin](../../../SPY-market-data/news-response-calibration/HOLDOUT.md)

| Time ET | call, purchases minus sales | Pluts, purchases minus sales | Next five minutes, RV |
|---|---:|---:|---:|
| 12:30 | −4 459 | +309 | 0,0874% |
| 13:16 | −461 | +2 523 | 0,1123% |

The numbers in the rows are cumulative. At 12:30, market makers bought 60,808 calls and sold 65 267. Each trade of one contract here carries the same weight, whereas its gamma varies with strike and term balance. Two RV numbers of one day do not allow us to judge the effect of hedging. The individual EOD file in the sample is marked as a partial sample. Cboe’s full commercial coverage covers the group’s four sites. [Product composition](https://datashop.cboe.com/cboe-options-open-close-volume-summary)

## Amendment to the expiry calendar

From the week of November 14, 2022, exchanges introduced regular expiry SPY on Tuesdays and Thursdays. Take 26 weeks on each side, launch week ruled out. For each full week, compare Tuesday/Thursday to Monday/Wednesday/Friday. Then compare this difference after and before the introduction. Initially, Mondays, Wednesdays and Fridays already had their expiry. With the reform, the listing horizon for Monday and Wednesday series has also changed. [Notification of the exchange](https://cdn.cboe.com/resources/product_update/2022/Update-Cboe-Options-to-List-SPY-and-QQQ-Tuesday-and-Thursday-Expiring-Weekly-Options.pdf) · [SEC decision](https://www.govinfo.gov/content/pkg/FR-2022-11-16/html/2022-24888.htm)

| Result, pp. | Difference of days to | After | Change of change [individual 95% CI] | p as amended by Holm |
|---|---:|---:|---:|---:|
| Daytime RV | −0,0483 | +0,0025 | +0,0507 [−0,0466; +0,1554] | 0,635 |
| RV 15–16 ET minus RV 14–15 ET | +0,0473 | +0,0509 | +0,0035 [−0,0514; +0,0547] | 0,895 |

A total of 210 full sessions, 22 full five-day weeks before and 20 after. RV is calculated on minute log returns. Bootstrap on four-week blocks takes into account the dependence within weeks; gaps in incomplete weeks are saved. The difference between the second half of the pre-reform period and the first half is −0.0200 and −0.0119 pp, respectively. Changes in the table are compatible with both growth and decline. A single calendar transition, accompanying listing changes and weekly news limit causal interpretation. The expiry availability was measured here, the gamma sign or hedge volume was not observed every day.

## Observable depth of quotation and the next price move

For five SPY sessions, on October 7–11, 2013, the sum of the last displayed bid and ask sizes before the start of the minute and the module of the next minute yield of the middle of quotes were considered. Within each half-hour, the bottom third of observations were compared in size to the top. The share of liquidity deeper than the first price is unknown; cancellations, reasons for changes in quotations and the direction of the hedge in this source were not observed. This is a different sample, it cannot be timed together with two C1 slices. [Fixed archive of quotations](https://github.com/QuantConnect/Lean/tree/2b0fd2e6078575fcfd70d4d5b2ff91342f37953c/Data/equity/usa/second/spy) · [Formation of a quotation bar](https://www.quantconnect.com/docs/v2/writing-algorithms/securities/asset-classes/us-equity/data-preparation)

The average contrast of “small minus large displayed volume” was −0.129 bp of the next absolute price change. Direction is positive in 2 out of 5 days. To change this contrast in the last hour relative to the penultimate estimate −0.516 bp, positive in 1 of 5. The conditional bilateral p after the Holm correction is 1.00 and 0.75. In five consecutive sessions, even five identical characters give a minimum bilateral p = 0.0625 until amended. Both valuations refer to the normal movement of the market; each trading minute is taken into account only intraday.

## Limit of direct verification and reproduction

A useful reference point from the literature is a study where these exchanges allow you to accumulate signed positions of market makers for each series from the beginning of its circulation and evaluate the minute total gamma. The authors studied SPX/SPXW options, whereas here the SPY object is studied. The series would require initial balances or trades from the time of listing, a participant and a party across all significant venues, synchronous options prices, the depth of the underlying asset, and a way to separate the hedge from the news. Even option positions provide an estimated need for a hedge; verification of specific trades will require observable performances or an independent source of variation. [Study with data by category of counterparties](https://cdn.cboe.com/resources/education/research_publications/gammasqueezes.pdf) · [Specification of NYSE TAQ quotations](https://www.nyse.com/publicdocs/nyse/data/Daily_TAQ_Client_Spec_v3.3a.pdf)

From the root of the project: `.venv/bin/python comparison/hypothesis-checks/four-market-checks/04-empirical/run.py`. The downloader checks SHA-256 for two types of public archives and a large SPY file. The Cboe sample with specifications has SHA-256 `445cd9d658dc06028c286e09d4ac4818bd5884d7da8addd7509f3a0fa4840552`. Raw market files remain in the source/user cache. You can repeat with the original data without entering the API key.

[Plan before measurements](PLAN.md) · [Code](run.py) · [Flow slices C1](dealer_snapshots.csv) · [Full weeks and exceptions](calendar_weeks.csv) · [Calendar comparison statistics](calendar_summary.csv) · [Quotation slices of 30 minutes](quote_bands.csv) · [Paired results by day](quote_days.csv) · [Quotation statistics](quote_summary.csv)
