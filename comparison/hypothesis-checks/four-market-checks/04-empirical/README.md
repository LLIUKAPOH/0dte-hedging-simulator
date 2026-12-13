# What SPY trades and quotes can establish

**The data cannot identify the causal effects in H1–H3.** Two snapshots show market makers’ trades on one venue on one day. Estimating aggregate gamma requires opening positions by strike, trades across venues and gamma by contract. We also lack a counterfactual price path with the same news and a fixed hedge.

## Market-maker order flow on Cboe C1

Both snapshots cover SPY options expiring on March 28, 2025. Net purchases are cumulative contract purchases minus sales for market makers, excluding broker-dealers. RV uses the next five one-minute SPY returns from the snapshot time. We use exchange timestamps without adjusting for delivery delays. [Sample of Cboe](https://datashop.cboe.com/download/sample/218) · [Site specification and coverage](https://datashop.cboe.com/cboe-options-open-close-volume-summary) · [SPY minute OHLC data and source](../../../SPY-market-data/news-response-calibration/HOLDOUT.md)

| Time ET | Net call purchases | Net put purchases | RV over the next five minutes |
|---|---:|---:|---:|
| 12:30 | −4 459 | +309 | 0.0874% |
| 13:16 | −461 | +2 523 | 0.1123% |

At 12:30, market makers had bought 60,808 calls and sold 65,267. Each contract carries equal weight in these counts, but gamma varies with strike and remaining maturity. Two observations cannot identify the hedging effect. The end-of-day sample is partial. Full commercial coverage spans four Cboe venues. [Product composition](https://datashop.cboe.com/cboe-options-open-close-volume-summary)

## Change in the expiry calendar

Regular Tuesday and Thursday SPY expirations began in the week of November 14, 2022. We take 26 weeks on each side, excluding the launch week. For each full week we subtract the Monday, Wednesday and Friday average from the Tuesday and Thursday average. We then compare this gap before and after the change. Monday, Wednesday and Friday expirations already existed. The Monday and Wednesday listing horizons also changed. [Notification of the exchange](https://cdn.cboe.com/resources/product_update/2022/Update-Cboe-Options-to-List-SPY-and-QQQ-Tuesday-and-Thursday-Expiring-Weekly-Options.pdf) · [SEC decision](https://www.govinfo.gov/content/pkg/FR-2022-11-16/html/2022-24888.htm)

| Outcome (pp) | Weekday gap before | Gap after | Change [individual 95% CI] | Holm-adjusted p |
|---|---:|---:|---:|---:|
| Daily RV | −0.0483 | +0.0025 | +0.0507 [−0.0466, +0.1554] | 0.635 |
| RV 15–16 ET minus RV 14–15 ET | +0.0473 | +0.0509 | +0.0035 [−0.0514, +0.0547] | 0.895 |

The sample includes 210 full sessions, or 22 complete five-day weeks before and 20 after. We use minute log returns and a four-week block bootstrap that preserves gaps from incomplete weeks. Within the pre-change period, the second half minus the first gives −0.0200 and −0.0119 pp, respectively. Both intervals in the table allow increases and declines. One calendar change, concurrent listing changes and weekly news limit causal interpretation. Expiry availability is observed, while daily gamma signs and hedge volumes are unknown.

## Displayed depth and the next price move

For October 7–11, 2013 we sum the last displayed bid and ask sizes before each minute and measure the absolute midquote return over the next minute. We compare the bottom and top thirds by displayed size within each half-hour. We lack depth beyond the best prices, cancellations, motives and hedge direction. These five SPY sessions do not overlap the C1 snapshots. [Fixed archive of quotations](https://github.com/QuantConnect/Lean/tree/2b0fd2e6078575fcfd70d4d5b2ff91342f37953c/Data/equity/usa/second/spy) · [Formation of a quotation bar](https://www.quantconnect.com/docs/v2/writing-algorithms/securities/asset-classes/us-equity/data-preparation)

The next absolute return averaged 0.129 bp less after low displayed size than after high size. The signed contrast was −0.129 bp and positive on 2 of 5 days. Its change from the penultimate to the final hour averaged −0.516 bp and was positive on 1 of 5 days. Conditional two-sided Holm-adjusted p-values were 1.00 and 0.75. With only five days, even five identical signs give a minimum raw two-sided p of 0.0625. We use intraday moves only.

## Limits and reproduction

Research on SPX/SPXW reconstructs signed market-maker positions from listing onward to estimate aggregate minute gamma. For SPY we would need opening holdings or complete trade histories, participant types and trade sides across venues, synchronized option prices, underlying depth and a way to separate hedging from news. Positions indicate potential hedge demand. Identifying actual trades requires execution data or independent variation. [Study with data by category of counterparties](https://cdn.cboe.com/resources/education/research_publications/gammasqueezes.pdf) · [Specification of NYSE TAQ quotations](https://www.nyse.com/publicdocs/nyse/data/Daily_TAQ_Client_Spec_v3.3a.pdf)

Run `python comparison/hypothesis-checks/four-market-checks/04-empirical/run.py` from the repository root in the v5 environment. The downloader verifies SHA-256 hashes for both public archive types and the large SPY file. The Cboe sample with specifications has SHA-256 `445cd9d658dc06028c286e09d4ac4818bd5884d7da8addd7509f3a0fa4840552`. Raw files remain in the local cache. Reuse the original files without an API key.

[Plan before measurements](PLAN.md) · [Code](run.py) · [C1 snapshots](dealer_snapshots.csv) · [Full weeks and exceptions](calendar_weeks.csv) · [Calendar comparison statistics](calendar_summary.csv) · [Half-hour quote summaries](quote_bands.csv) · [Paired results by day](quote_days.csv) · [Quotation statistics](quote_summary.csv)
