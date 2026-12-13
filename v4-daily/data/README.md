# Market data

Source [HistoricalData.net, free stock selection and ETF for 2022H2](https://historicaldata.net/stocks.html). Take minute deals **SPY**A tradable fund tracking the S&P 500. Their prices characterize the base market. From this sample, it is impossible to restore dealer positions, order book depth and SPX/SPY options. The historical period includes the volatile year 2022; it does not represent all market modes.

The supplier's page is archived `stocks_sample_2022H2.zip`. Money, account and token are not required. The archive uses exactly one file `minute_by_symbol/SPY_minute.csv` SHA-256 `e1b52a0ccc99b3e5b3a526db68c75615984fefc86cae328c9b1a19cbf67857ef`. License of the supplier in the archive and [on his website](https://historicaldata.net/terms.html#license) Allows research and publication of aggregated results. Archives and derived series of returns are stored in an ignored directory `.cache/`. They should not be included in an open repository.

From the v4-daily folder, you can play the preparation with the command:

```sh
python3 support/calibration.py
```

The script on the standard Python 3.10+ library opens a public page, finds a link to the free archive, downloads it, checks the SHA-256 SPY file and creates:

- `data/calibration.json` numerical parameters of the training sample and aggregates for model verification.
- `data/.cache/returns.csv` Local row with fields `date,minute,log_return,split`. The index of minutes starts from zero.

Local archives can be transferred `python3 support/calibration.py --archive /path/to/archive.zip'.

## Period and definitions

Use only minutes with the supplier's mark `reg`, from 09:30 to 15:59 inclusive (New York, bar start time). It takes exactly 390 unique minutes a day. The source contains 127 sessions; the shortened session on November 25 (210 minutes) is excluded, the remaining 126 are kept without interpolation.

In the first minute of the day, $r_0=\ln(C_0/O_0)$, where $O_0$ opens the first minute bar and $C_0$ closes it. In the remaining minutes, $r_t=\ln(C_t/C_{t-1})$. Night races are ruled out. Intraday, actual unadjusted prices are used; corporate events between days are not included in returns.

| Selection | Period | Days | Minutes | Minute σ | Average daily RV | Correlation of Neighbouring Return Modules | Excess of one-minute returns |
|---|---|---:|---:|---:|---:|---:|---:|
| Training | 01.07–30.09.2022 | 64 | 24 960 | 0,05253% | 0,9932% | 0,222 | 11,394 |
| Verification | 03.10–30.12.2022 | 62 | 24 180 | 0,05724% | 1,0780% | 0,236 | 17,218 |

Minute σ is the selective standard deviation of the combined intraday returns, in `calibration.json` It's written in fractions. For tail events, the learning first percentile of the log-yield is equal −0.00136124. All percentiles are linearly interpolated between neighboring ordinal statistics (type 7 method). Excess is calculated by the central moments divided by the number of observations. Laga 1 correlations are counted between adjacent minutes within the session. The average daily RV is the average of the roots of sums of squares of minute returns on full days, without annulling. The two windows at the end of the day use the same 60 minutes: 14:00–14:59 and 15:00–15:59. The postponed period is not used to select the parameters of the simulator.

Price data does not identify a single combination of fundamental value volatility, trading liquidity, and participant activity. Calibrates the scale of returns of the underlying asset. If the depth of the market or the size of the hedged position is given in a scenario, they cannot be attributed to an empirical estimate from these series.

Comparison with model scenarios `python support/calibration.py --holdout-facts` In the context of the project, additionally recorded `data/holdout_facts.json`. One function `validation.facts` determines the indicators for both the market and the simulator: RV in percentage, correction of the final sample for excess, fraction of minutes with an absolute change greater than three training σ. Therefore, estimates of excess with and without correction in the two JSONs differ slightly.
