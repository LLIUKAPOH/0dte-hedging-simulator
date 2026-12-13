# Verification of the v5 market on materials of classes 11–12

[Plan and additions prior to individual launches](PLAN.md) · [daytime](summary.csv) · [minutely](minute_summary.csv) · [length](length_summary.csv) · [repeat H1-H3](hedge_tests.json)

Calculations use unchanged v5. The new indicators were not involved in the setup. Sources of definitions — D. A. Bashminova, Financial Mathematics, Summary 11, §§ 11.6–11.8, tables 5 and 7, lectures and seminars 11–12. In each model cell, the average and sample standard deviation of the estimate for 64 independent paths are given. For each trip, there is one warm-up day and 252 saved sessions of 390 minutes. The depth is 1×, 100 agents participate in the auction.

| Daily indicator | SPY | Fixed hedge | −γ, pounding | +γ, hedge every minute |
|---|---:|---:|---:|---:|
| Annual volatility, % | 11,83 | 16,07 ± 1,05 | 16,10 ± 1,05 | 16,11 ± 1,06 |
| Kurtosis | 5,47 | 4,26 ± 0,91 | 4,25 ± 0,91 | 4,23 ± 0,92 |
| Yields, lag 1 | −0,018 | −0,011 ± 0,073 | −0,013 ± 0,073 | −0,013 ± 0,073 |
| Modules, lag 1 | 0,130 | 0,065 ± 0,065 | 0,065 ± 0,066 | 0,062 ± 0,067 |
| Modules, lag 5 | 0,108 | −0,003 ± 0,069 | −0,001 ± 0,070 | −0,003 ± 0,068 |
| Modules, lag 20 | 0,097 | −0,011 ± 0,055 | −0,010 ± 0,055 | −0,013 ± 0,054 |
| Lever effect | −0,095 | −0,006 ± 0,067 | −0,006 ± 0,066 | −0,006 ± 0,066 |
| Volume, lag 1 | 0,596 | 0,580 ± 0,050 | 0,561 ± 0,056 | 0,555 ± 0,058 |
| Volume and daily RV | 0,775 | 0,977 ± 0,006 | 0,969 ± 0,007 | 0,965 ± 0,007 |
| Average daily RV, % | 0,642 | 0,985 ± 0,035 | 1,009 ± 0,035 | 1,029 ± 0,033 |

## Units and Limits of Comparison

- Daily yields are measured from opening to closing. Kurtosis is equal to the central moment of the fourth order, divided by the square of dispersion. Normal reference point equals 3. The annual volatility is 100 × √252 × standard deviation of the yield with the T divisor. The daily RV is considered separately for intraday log returns.
- Lag is measured in full sessions. Use Pearson correlations. The leverage effect is the correlation of the yield today with the yield modulus tomorrow. Seminar 12 uses the initial return module. Option centered from seminar 11 saved in the fields `seminar11_centered_*`. On the autocorrelation chart, the band covers the interval from the 10th to the 90th percentile of model estimates. [Scheduling code](figures_validation.py). Intervals for combined moments are in [year-end](../daily-stylized-facts/summary.csv).
- [SPY, minute bars](https://github.com/Ascensao/Intraday-momentum-strategy/blob/5a9e956994d1ca9ef16e5e0ae6af4ce4e04e87eb/spy_intra_data.csv) from April 1, 2024 to April 4, 2025. Of the 255 dates, three with incomplete sets of minutes are excluded. The period follows the quarter of selection of the time of attenuation of activity. [Sample composition and SHA-256](coverage.json) They record the input data. For one year, the interannual SPY spread cannot be estimated.
- S&P 500 Learning Retrieved from GSPC Column File `stockdata.csv` seminary 11. From January 3, 2007 to March 1, 2016, there are 2,306 closing prices. Those returns include the night. [Only aggregates and SHA-256 are saved](course_reference.json). In [table for 2,305 sessions](length_summary.csv) GSPC indicators are calculated at these prices according to seminar formulas 12. Seminar 12 itself uses a different file with a different number of observations, so the numbers from its output may differ.
- In fixed mode, dealers score a hedge at the opening and close it after the session. These deals take place outside the auction. Yields, auction volumes and RVs are checked against the archival option without options for each day. Balances and contributions to price changes are checked for all three annual regimes in the [reconciliation journal](integrity.json).
- 32 new paths with 2,305 sessions were taken to test the length of the series. The first 252 days are compared to the same continuous path. The autocorrelations of the modules on the lags 5 and 20 along the long paths are 0.007 and −0.002. For normal series in the annual table, the SPY scale is taken, in the long - the scale of the training series.

## What Changes When Mechanisms Are Disabled

Normal news, instead of the Student shocks, lowered the average minute kurtosis from 11.73 to 4.88. Eliminating the day-scale scatter reduced daytime urtosis from 4.26 to 3.02. If you keep the scatter, but remove the autoregression, the autocorrelation of the modules of the neighboring days drops from 0.065 to −0.001. These properties are partly determined by the outward flow of news and applications.

In 64 new scenarios, the H1 and H2 tests maintained support in both v5 and normal news with a constant daily scale. For the H3, there are two reductions in each series. One Holm correction covers six one-sided checks. Prior to this, the initial three results were reproduced in scenarios 20 261 122–20 261 185.

## Reproduction

Starting from the root of a repository with dependencies [v5](../../../v5/requirements.txt). To recalculate SPY, you need access to the source or cache of the original CSV with the checksum. A network is not required to view the finished tables and check the results. [Reconciliation script](check_results.py) Recalculates daily values, volume-to-RV relationship, 21-day sums kurtosis, and autocorrelation band boundaries along stored trajectories.

```sh
v5/.venv/bin/python comparison/SPY-market-data/course-validation/run.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/summarize.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/intraday.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/length_check.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/figures_validation.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/check_results.py
```

Script `figures_validation.py` creates two files in this folder, `market-acf.svg` and `hedge-timing.svg`. We need a second timetable [schedule comparison](../../hedge-frequency-and-rv/h3-current-schedule-phases/summary.csv).

To re-read the training data, add to the command `summarize.py` argument `-stockdata /path/k/stockdata.csv`. Without an argument, a saved aggregate is used. The script of reconciliation reads as well [results in five positions](../../hypothesis-checks/h1-position-size/).

| Files | Contents |
|---|---|
| [run.py](run.py), [controls.npz](controls.npz) | Five options on 64 yearly paths. Fields by day - log-yield, RV in units, volume. |
| [summarize.py](summarize.py), [by_seed.csv](by_seed.csv) | Estimates of individual runs, including two active hedges from [archive](../daily-stylized-facts/daily.npz). |
| [autocorrelation.csv](autocorrelation.csv), [pooled.json](pooled.json), [paired_changes.csv](paired_changes.csv) | Lags 1-20, combined turtosis, changes v5. |
| [intraday.py](intraday.py), [minute_by_seed.csv](minute_by_seed.csv) | Minute correlations, kurtosis, proportion of large movements, sign change and RV with two steps of observation. |
| [length_check.py](length_check.py), [long_paths.npz](long_paths.npz), [length_by_seed.csv](length_by_seed.csv) | 32 sequencings of daily returns and their estimates. |
| [hedge_pairs.csv](hedge_pairs.csv), [hedge_tests.json](hedge_tests.json) | H1, H2 and the difference H3 for each scenario, statistic, interval and Holm correction. |
