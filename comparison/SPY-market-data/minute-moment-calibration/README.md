# How much does v5 allow you to approximate the minute dynamics to SPY?

When adjusted to 61 full April–June 2023 sessions for 512 individual model scenarios, the average daily RV was 0.576% against the target of 0.588%. Both minute correlations also came close to SPY. When transferring settings from January to March, the accuracy is noticeably lower.

## Comparison with April-June

The same 512 independent scenarios are used in the model columns, three days after heating up. The parameters are selected in another series of 256 scenarios. In the last column, the absolute gap reduction for the April-June setting relative to the original v5 is reduced.

| Indicator | SPY | Reference v5 | Set up for January-March | Setup for April-June | Closing the Gap |
|---|---:|---:|---:|---:|---:|
| Average daily RV | 0,588% | 0,974% | 0,871% | 0,576% | 96.9% |
| Correlation of Neighboring Minute Returns | −0,0097 | +0,0162 | +0,0094 | −0,0142 | 82.5% |
| Correlation of their modules | 0,1867 | 0,1304 | 0,2429 | 0,1973 | 81.2% |

On 64 scenarios from the report, the original v5 reproduced 0.934%, +0.0289 and 0.1067. Calibration for April-June on the same scenarios gave 0.538%, +0.0010 and 0.1595. The absolute gap decreased by 85.6%, 72.4% and 66.0%, respectively. Values depend on the sample of model days. On the 256 scenarios used for the selection, all three target points are reproduced before rounding.

## What changed?

| Engine setup | Reference v5 | January-March | April-June |
|---|---:|---:|---:|
| Minute scale of log changes, minute_sigma | 0,0005253 | 0,0005100 | 0,0003124 |
| Multiplier of random customer requests, client_factor | 1,000 | 1,039 | 1,226 |
| Distribution of daily log activity, daily_log_sd | 0,295 | 0,495 | 0,411 |

The April-June period required a smaller overall fluctuation scale, a 22.6% increase in random customer requests, and a greater variation in activity between days. All parameters within the given boundaries. The implementation uses the original v5 auction without options at a depth of 1×.

**Restriction.** After dividing the minute returns by the own-day RMS, the correlation of modules is 0.036 in the configured model and 0.129 in the SPY. The standard deviation of the logarithm of the daily RV in the model is 0.419 vs. 0.200 in SPY. The overall coincidence in the correlation of modules is achieved largely due to stronger differences between days. Within the day, the relationship between the magnitudes of neighboring movements remains weaker than observed.

**Inter-block transfer.** In January-March, the average daily RV SPY was 0.893%, in April-June - 0.588%. With the settings of the first quarter compared to the second by 512 scenarios, the gap in RV decreased by 26.6%, in correlation of yields by 26.0%, in correlation of modules by 0.2%. April-June has already featured in the diagnostics of the project. Fitting this quarter itself is achievable accuracy for a known market regime.

## Reproduction

From the root of the project run `.venv/bin/python comparison/SPY-market-data/minute-moment-calibration/calibrate.py`. The code loads verified minute data through [loader](../news-response-calibration/data_audit.py)Freezes the first set of parameters before moving to the second quarter and compares the original v5 with the numbers of the published table.

- [Selection plan](PLAN.md) and [code](calibrate.py).
- Full parameters, goals and achieved points on training scenarios for [January-March](fit_2023Q1.json) and [April-June](fit_2023Q2.json).
- [All indicators](moments.csv) and [pre- and post-selection](gaps.csv). The label published_64 refers to the previous series of the report, separate_512 is a separate series.
