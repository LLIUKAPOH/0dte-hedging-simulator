# v4-daily · Time-varying daily volatility with Gaussian news

This directory contains a standalone version of the 0DTE simulator, its inputs and saved results. We set dealer exposure and market depth as experimental inputs. [Auction and options](docs/BASE_MODEL.md) · [Hypotheses and tests](docs/PROTOCOL.md) · [Sources](docs/SOURCES.md)

## Run this release

Use Python 3.12 and run the following commands from this directory.

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python support/external_validation.py
python experiment.py
python support/stage.py --seed 42 --output trace.csv
~~~

After setup, the experiment runs offline. The file `release.json` identifies the release and `settings.py` verifies the saved parameters by SHA-256. The engine uses `version=1` for the stock market alone, `2` for the opening hedge and `3` for a market that allows rebalancing. A separate parameter specifies the shock process. By default `support/stage.py` traces the hedging market in this release.

## Calibration without options

We fit a stationary daily log-volatility process to 64 full SPY sessions from July–September 2022. The centered state follows `z[d] = φ z[d−1] + η[d]` with φ = 0.5887 and stationary standard deviation s = 0.2952. The daily multiplier `exp(z[d] − s²)` has a mean square of one and scales public news and random client orders. We calibrated the news amplitude of 1.09395 without options. Dealers use only the volatility estimate available when they compute delta.

After removing the intraday profile and daily scale, we compared the frequency of standardized moves beyond thresholds of 2, 3 and 4 over two consecutive 16-session training blocks. The mean error was 1.639 for Gaussian news and 0.129 for Student t news with five degrees of freedom. The t distribution performed better in both blocks. These scores measure model fit. This intermediate version retains Gaussian news to isolate the change in daily volatility and scale. [Calibration plan](docs/FIT_PROTOCOL.md) · [Candidate scores](data/v4_fit_diagnostics.json)

To reproduce the fit, run `python support/calibration.py` followed by `python support/fit_v4.py --output-dir reproduced_fit`. Compare the output with `data/v4_fit.json`. See [training data](data/README.md).

## SPY holdout

The holdout covers 62 full sessions from January 3 to March 31, 2023. We selected the period before viewing the results. To retrieve Polygon minute bars, verify their SHA-256 digest and time grid, and recompute the statistics, run `python support/external_validation.py --refresh-spy`. [Data and limitations](data/new_period.md) · [Validation plan](docs/VALIDATION_PLAN.md) · [Option-free results](results/external_validation.csv)

## Hedging results

Each of 64 independent seeds supplies common shocks to 20 configurations. Discard the first session and measure the next three. H1 compares daily hedging effects at 0.5× and 2× depth under short gamma. H2 measures the change in this gap from the penultimate to the final hour. Both use percentage points of RV. H3 measures the share of lower-RV pairs under long gamma at 1× depth. Intervals are pointwise and decisions use Holm correction at 5%.

| Hypothesis | Estimate | 95% CI | Holm-adjusted p |
|---|---:|---:|---:|
| H1_day | 0.066476 | [0.056108, 0.076843] | 4.994e-19 |
| H2_last_hour | 0.036215 | [0.021935, 0.050496] | 3.774e-06 |
| H3_positive_gamma | 0.171875 | [0.089049, 0.286754] | 1 |

H1 and H2 received support. H3 did not. [Full tests](results/tests.json) · [Observations by seed](results/replications.csv) · [Sensitivity plot](results/effects.png)

Estimates of daily persistence rely on a short history. The holdout covers one quarter. The model assumes light-tailed client orders, constant depth within each scenario and no forced liquidations. SPY prices alone cannot identify actual dealer positions.
