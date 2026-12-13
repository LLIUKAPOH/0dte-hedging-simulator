# SPY market data for calibration and validation

We use one-minute price bars for **SPY**, the exchange-traded fund tracking the S&P 500, from [HistoricalData.net’s free US stock and ETF sample for the second half of 2022](https://historicaldata.net/stocks.html). This period includes substantial volatility and covers only a subset of market conditions. The sample measures the scale of underlying returns. It cannot identify dealer positions, order book depth or SPX/SPY option activity. Several combinations of fundamental volatility, liquidity and trader activity can produce similar returns. Market depth and hedge position sizes therefore enter the model as scenario inputs.

## Source and reproduction

The provider offers `stocks_sample_2022H2.zip` without a fee, account or access token. We use only `minute_by_symbol/SPY_minute.csv` from the archive. Its SHA-256 digest is `e1b52a0ccc99b3e5b3a526db68c75615984fefc86cae328c9b1a19cbf67857ef`.

The provider’s license, included in the archive and [published online](https://historicaldata.net/terms.html#license), permits research and publication of aggregate results. Keep the archive and derived return series in the Git-ignored `data/.cache/` directory and out of public repositories.

Run the following command from `v4-daily/` with Python 3.10 or later.

```sh
python3 support/calibration.py
```

The calibration script uses the Python standard library to locate and download the archive, verify the SPY file against its SHA-256 digest and write two files.

- `data/calibration.json` contains training parameters and aggregate validation statistics.
- `data/.cache/returns.csv` contains the local return series with columns `date,minute,log_return,split`. Minute indices start at zero.

To use an existing archive, run `python3 support/calibration.py --archive /path/to/archive.zip`.

## Sample and return definitions

We retain bars marked `reg` with start times from 09:30 through 15:59 New York time. Each full session must contain 390 distinct minutes. Of 127 sessions, we exclude the shortened November 25 session (210 minutes) and retain 126 without interpolation. We use the training period to select simulator parameters and reserve the later period for validation.

For the first minute of each day, $r_0=\ln(C_0/O_0)$, where $O_0$ and $C_0$ are the opening and closing prices of the first bar. For subsequent minutes, $r_t=\ln(C_t/C_{t-1})$. We use unadjusted intraday prices. The construction excludes overnight returns and corporate actions between sessions.

| Sample | Period in 2022 | Days | Minutes | One-minute σ | Mean daily RV | Lag-one correlation of absolute returns | Excess kurtosis of one-minute returns |
|---|---|---:|---:|---:|---:|---:|---:|
| Training | July 1 – September 30 | 64 | 24,960 | 0.05253% | 0.9932% | 0.222 | 11.394 |
| Holdout | October 3 – December 30 | 62 | 24,180 | 0.05724% | 1.0780% | 0.236 | 17.218 |

- **Return scale and tails.** One-minute σ is the sample standard deviation of pooled intraday log returns. The JSON file stores it as a fraction. The first percentile of training returns, −0.00136124, defines the lower-tail threshold. We calculate percentiles by linear interpolation between adjacent order statistics (type 7).
- **Volatility.** Daily realized volatility (RV) is the square root of the sum of squared one-minute log returns. We average it across full days without annualizing. The final two hourly windows each contain 60 minutes, from 14:00 through 14:59 and from 15:00 through 15:59.
- **Dependence and tails.** Lag-one correlations use adjacent minutes within the same session. The table reports excess kurtosis as the fourth central moment divided by the squared second central moment, minus three. Both moments use the observation count as the denominator.

## Comparing the holdout with the simulator

With the project dependencies installed, run `python support/calibration.py --holdout-facts` to also generate `data/holdout_facts.json`. The same `validation.facts` function computes statistics for SPY and simulated paths. It reports RV in percent, applies a finite-sample correction to excess kurtosis and counts the fraction of minutes with absolute returns above three times the training σ. This correction explains the small difference in excess kurtosis between the two JSON files.
