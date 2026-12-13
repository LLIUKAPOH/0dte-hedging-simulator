# Fitting v5 to three statistics of SPY minute returns

Using parameters fitted to 61 full sessions from April–June 2023, the model averaged 0.576% daily RV across 512 scenarios versus 0.588% for SPY. Both minute correlations also approached their targets. Parameters fitted to January–March performed less well.

## Comparison with April-June

All model columns use the same 512 independent scenarios with three measured days after warm-up. We fitted parameters on 256 separate scenarios. The last column gives the percentage reduction in the absolute gap relative to v5 after fitting April–June.

| Indicator | SPY | Reference v5 | January–March fit | April–June fit | Closing the Gap |
|---|---:|---:|---:|---:|---:|
| Average daily RV | 0.588% | 0.974% | 0.871% | 0.576% | 96.9% |
| Lag-one return autocorrelation | −0.0097 | +0.0162 | +0.0094 | −0.0142 | 82.5% |
| Lag-one absolute-return autocorrelation | 0.1867 | 0.1304 | 0.2429 | 0.1973 | 81.2% |

On the report’s 64 scenarios, v5 reproduced 0.934%, +0.0289 and 0.1067. The April–June calibration produced 0.538%, +0.0010 and 0.1595, reducing absolute gaps by 85.6%, 72.4% and 66.0%. Results vary across samples. All three targets matched before rounding on the 256 fitting scenarios.

## What changed?

| Engine setup | Reference v5 | January-March | April-June |
|---|---:|---:|---:|
| One-minute log return scale, minute_sigma | 0.0005253 | 0.0005100 | 0.0003124 |
| Client order multiplier, client_factor | 1.000 | 1.039 | 1.226 |
| Standard deviation of log daily activity, daily_log_sd | 0.295 | 0.495 | 0.411 |

The April–June fit required a smaller return scale, 22.6% larger random client orders and greater variation in daily activity. All parameters stayed within the specified bounds. The auction follows v5 at depth 1× without options.

**Limitation.** After dividing minute returns by their daily RMS, absolute-return autocorrelation was 0.036 in the calibrated model and 0.129 in SPY. The standard deviation of log daily RV was 0.419 versus 0.200. Greater variation between days accounts for much of the apparent fit. Within-day persistence remains too weak.

**Transfer across quarters.** Mean daily SPY RV fell from 0.893% in January–March to 0.588% in April–June. Applying first-quarter parameters to the second quarter across 512 scenarios reduced the RV gap by 26.6%, the return autocorrelation gap by 26.0% and the absolute-return autocorrelation gap by 0.2%. Earlier diagnostics already used April–June. Fitting that quarter directly measures attainable accuracy in a known market regime.

## Reproduction

Activate the v5 environment and run `python comparison/SPY-market-data/minute-moment-calibration/calibrate.py` from the project root. The [loader](../news-response-calibration/data_audit.py) verifies the minute data. The code fixes first-quarter parameters before examining the second quarter and compares the v5 estimates with the published table.

- [Selection plan](PLAN.md) and [code](calibrate.py).
- Fitted parameters, targets and training estimates for [January–March](fit_2023Q1.json) and [April–June](fit_2023Q2.json).
- [Statistics](moments.csv) and [gaps before and after calibration](gaps.csv). The report uses `published_64`. The independent evaluation uses `separate_512`.
