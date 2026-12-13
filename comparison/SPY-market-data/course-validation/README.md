# Market diagnostics for v5 using Lectures and Seminars 11–12

[Plan and amendments](PLAN.md) · [Daily statistics](summary.csv) · [Minute statistics](minute_summary.csv) · [Series length](length_summary.csv) · [H1–H3 replication](hedge_tests.json)

We kept v5 fixed and reserved these diagnostics for validation. Definitions follow D. A. Bashminova, Financial Mathematics, Lecture 11 notes §§ 11.6–11.8, Tables 5 and 7, and Lectures and Seminars 11–12. Each model entry shows the mean ± sample standard deviation across 64 independent paths. Each path has one warm-up day and 252 measured sessions of 390 minutes, 100 agents and depth 1×.

| Daily statistic | SPY | Fixed hedge | −γ, minute hedging | +γ, minute hedging |
|---|---:|---:|---:|---:|
| Annual volatility, % | 11.83 | 16.07 ± 1.05 | 16.10 ± 1.05 | 16.11 ± 1.06 |
| Kurtosis | 5.47 | 4.26 ± 0.91 | 4.25 ± 0.91 | 4.23 ± 0.92 |
| Returns, lag 1 | −0.018 | −0.011 ± 0.073 | −0.013 ± 0.073 | −0.013 ± 0.073 |
| Absolute returns, lag 1 | 0.130 | 0.065 ± 0.065 | 0.065 ± 0.066 | 0.062 ± 0.067 |
| Absolute returns, lag 5 | 0.108 | −0.003 ± 0.069 | −0.001 ± 0.070 | −0.003 ± 0.068 |
| Absolute returns, lag 20 | 0.097 | −0.011 ± 0.055 | −0.010 ± 0.055 | −0.013 ± 0.054 |
| Leverage effect | −0.095 | −0.006 ± 0.067 | −0.006 ± 0.066 | −0.006 ± 0.066 |
| Volume, lag 1 | 0.596 | 0.580 ± 0.050 | 0.561 ± 0.056 | 0.555 ± 0.058 |
| Volume and daily RV | 0.775 | 0.977 ± 0.006 | 0.969 ± 0.007 | 0.965 ± 0.007 |
| Average daily RV, % | 0.642 | 0.985 ± 0.035 | 1.009 ± 0.035 | 1.029 ± 0.033 |

## Units and limits of the comparison

- Daily returns run from open to close. Kurtosis is the fourth central moment divided by the squared variance. Its Gaussian benchmark is 3. Annualized volatility equals 100 × √252 × the standard deviation of daily returns using divisor T. Daily RV uses intraday log returns.
- Lags count full sessions. We use Pearson correlations. Leverage measures the correlation between today’s return and tomorrow’s absolute return. Seminar 12 uses uncentered absolute returns. The centered Seminar 11 estimates appear in `seminar11_centered_*`. The [autocorrelation chart](figures_validation.py) shows the 10th to 90th percentiles of the model estimates. See the [pooled estimates and intervals](../daily-stylized-facts/summary.csv).
- [SPY minute bars](https://github.com/Ascensao/Intraday-momentum-strategy/blob/5a9e956994d1ca9ef16e5e0ae6af4ce4e04e87eb/spy_intra_data.csv) cover April 1, 2024 to April 4, 2025, after the quarter used to select the activity decay time. We excluded three incomplete dates out of 255. The [sample description and SHA-256](coverage.json) identify the input file. One year cannot establish year-to-year variation in SPY.
- The S&P 500 reference series uses the GSPC column in Seminar 11’s `stockdata.csv`. Its 2,306 closing prices span January 3, 2007 to March 1, 2016. Returns include overnight moves. We retain [aggregates and SHA-256](course_reference.json). The [2,305-session table](length_summary.csv) applies the Seminar 12 formulas to these prices. Seminar 12 uses a different file and sample size.
- Dealers establish the fixed hedge at the open and unwind it at the close outside the auction. We checked daily returns, auction volumes and RV against the archived option-free run. The [audit log](integrity.json) covers balances and contributions to price changes in all three annual regimes.
- For 32 additional paths, we compared the first 252 days with the full 2,305-session path. Absolute-return autocorrelations on the longer paths were 0.007 and −0.002 at lags 5 and 20. The annual Gaussian benchmark uses the SPY scale and the longer benchmark uses the course series scale.

## Removing individual mechanisms

Gaussian news shocks in place of Student’s t shocks reduced mean minute-return kurtosis from 11.73 to 4.88. Holding daily activity constant reduced daily kurtosis from 4.26 to 3.02. Preserving variation in activity but removing its serial dependence reduced lag-one absolute daily return autocorrelation from 0.065 to −0.001. Exogenous news and order flows therefore explain part of these patterns.

We first reproduced the three original results for seeds 20,261,122–20,261,185. In 64 fresh scenarios, H1 and H2 retained support in both v5 and the Gaussian model with constant daily scale. H3 recorded only two decreases in each series. A single Holm correction covered all six one-sided tests.

## Reproduction

Run the commands from the repository root with the [v5 dependencies](../../../v5/requirements.txt). Recomputing the SPY series requires the original CSV or a cached copy with the matching checksum. The [offline verification script](check_results.py) uses saved paths to check daily statistics, the volume–RV correlation, kurtosis of 21-day returns and autocorrelation bands.

```sh
v5/.venv/bin/python comparison/SPY-market-data/course-validation/run.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/summarize.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/intraday.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/length_check.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/figures_validation.py
v5/.venv/bin/python comparison/SPY-market-data/course-validation/check_results.py
```

`figures_validation.py` writes `market-acf.svg` and `hedge-timing.svg` in this directory. The second figure uses the [schedule comparison](../../hedge-frequency-and-rv/h3-current-schedule-phases/summary.csv).

To read the original course data, pass `--stockdata /path/to/stockdata.csv` to `summarize.py`. Otherwise it uses saved aggregates. The verification script also reads the [five position sizes](../../hypothesis-checks/h1-position-size/).

| Files | Contents |
|---|---|
| [run.py](run.py) · [controls.npz](controls.npz) | Five variants on 64 annual paths. Daily fields include log return, RV in decimal units and volume. |
| [summarize.py](summarize.py), [by_seed.csv](by_seed.csv) | Path estimates including the two rebalancing regimes from the [archive](../daily-stylized-facts/daily.npz). |
| [autocorrelation.csv](autocorrelation.csv) · [pooled.json](pooled.json) · [paired_changes.csv](paired_changes.csv) | Lags 1–20, pooled kurtosis and differences from v5. |
| [intraday.py](intraday.py) · [minute_by_seed.csv](minute_by_seed.csv) | Minute correlations, kurtosis, large moves, sign reversals and RV at two intervals. |
| [length_check.py](length_check.py) · [long_paths.npz](long_paths.npz) · [length_by_seed.csv](length_by_seed.csv) | 32 daily return paths and their estimates. |
| [hedge_pairs.csv](hedge_pairs.csv) · [hedge_tests.json](hedge_tests.json) | Per-scenario contrasts for H1–H3, test statistics, intervals and Holm adjustments. |
