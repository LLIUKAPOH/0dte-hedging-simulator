# v4-daily – Variable daily volatility with normal news

Independent release of the simulator 0DTE. The parameters and data to run, the source code and the results are inside this folder. The size of the position and the depth parameter are given scenarioly. [Description of the auction and options](docs/BASE_MODEL.md), [hypothesis and statistical tests](docs/PROTOCOL.md), [source](docs/SOURCES.md).

## Run without access to other versions

From this folder, Python 3.12:

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python support/external_validation.py
python experiment.py
python support/stage.py --seed 42 --output trace.csv
~~~

After installing the packages, the experiment works offline. The release.json file specifies the current release profile, settings.py checks for SHA-256 saved settings. In the engine, the numerical argument version=1/2/3 selects the trading rules (base, fixed hedge, available rebalancing); the specification of market noise is transmitted by a separate parameter. The support/stage.py command by default reproduces the hedging market in the current release.

## Setting up without options

At 64 full sessions of SPY July–September 2022, the stationary daily log-volatility process was first evaluated. If z is its centered state, then z[d]=φz[d−1]+η[d]and the daily multiplier is exp(z)[d]−s²). Stationary standard deviation s = 0.2952, φ = 0.5887. Normation gives E[multiplier²]=1. The daily multiplier changes the size of public news and random customer orders. The amplitude of the public news 1.09395 is selected in the market without options. To calculate delta, the dealer uses only the volatility estimate available at this point.

The intraday profile and daily scale were then removed from the real and model minute returns. The selection of the public news family was tested on two consecutive blocks of 16 sessions within the training. According to the pre-recorded criterion for the frequency differences between the thresholds 2, 3 and 4 of the normalized units, the average error was 1.639 for Gaussian and 0.129 for Student t(5). Winning in both blocks. In this intermediate release, the Gaussian version is saved to separate the effect of day mode and scale settings. It is a criterion for selecting a specification, not a p-value or proof of a true distribution. [Protocol of settings](docs/FIT_PROTOCOL.md) · [All candidates' data and scores](data/v4_fit_diagnostics.json).

For independent repetition of settings: `python support/calibration.py`then `python support/fit_v4.py --output-dir reproduced_fit`. Check with data/v4_fit.json. The initial sample is described in [data/README.md](data/README.md).

## A new period of SPY

External sample recorded by availability before viewing the results: January 3 – March 31, 2023, 62 full sessions. Minute prices recovered from Polygon's publicly available unloading. The completeness of the grid and the SHA-256 file are checked when downloaded. `python support/external_validation.py --refresh-spy` It reproduces statistics from the original bars. [Source and limitations](data/new_period.md) · [Plan of verification](docs/VALIDATION_PLAN.md) · [Option-free results](results/external_validation.csv).

## Initial hypotheses with an updated market background

64 independent seed per configuration, 20 configurations, one warm-up day and three days of measurement. Both modes within the pair use the same external shocks. H1 is the difference in daytime effects between shallow and great depth. H2 is the difference between the depths to change the effect from the penultimate hour to the last. Both are expressed as percentage points of realized volatility. H3 is the proportion of pairs with less daily volatility at positive gamma and base depth. 95% intervals are individual; Holm solutions at α=0.05.

| Verification | Assessment | 95% DI | Holm-adjusted p |
|---|---:|---:|---:|
| H1_day | 0.066476 | [0.056108; 0.076843] | 4.994e-19 |
| H2_last_hour | 0.036215 | [0.021935; 0.050496] | 3.774e-06 |
| H3_positive_gamma | 0.171875 | [0.089049; 0.286754] | 1 |

Two main hypotheses received support within the model. An additional hypothesis of stabilization in most pairs with positive gamma was not confirmed. [All checks](results/tests.json) · [Results from seed](results/replications.csv) · [Sensitivity graph](results/effects.png).

News Profile and Daily Scale – Statistical Approximations. Interday persistence is estimated from a short history, and the observed quarter characterizes one external market regime. The model has limited tails of client applications, a constant depth within scenarios, and no margin liquidations. Conclusions about the positions of real dealers according to SPY prices cannot be obtained.
