# The Impact of Short-Dated Option Hedging on the Stability of an Agent-Based Market

This historical v3 simulator clears stock orders at one auction per minute. European calls expire at the end of each session. The same engine handles fixed and dynamic hedging at every depth. We calibrated the scale and intraday pattern of news to one-minute prices for SPY, the ETF tracking the S&P 500. Option positions and market depths are scenario inputs. The results below describe v3. The final report uses v5.

## Reproducing v3

Run these commands from the `v3/` directory in a clean checkout. We tested Python 3.12.

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python experiment.py
~~~

The experiment reads the saved calibration inputs offline and writes to `results/`. To preserve those files, run `python experiment.py --output /tmp/finmath-rerun` instead. To recalibrate, run `python support/calibration.py --holdout-facts` with internet access or a cached archive. See [data sources and metric definitions](data/README.md).

## Inspecting individual simulations

| Historical stage | Command from `v3/` | What to inspect |
|---|---|---|
| v1-market | `python support/stage.py 1` | Clearing, mean reversion toward fundamental value, noise orders and trend trading with zero option exposure. |
| v2-static | `python support/stage.py 2` | Option trades, the opening hedge, expiry and cash settlement. The hedge trades separately at the prevailing price, leaving the intraday price path identical to v1. |
| v3-study | `python support/stage.py 3 --seed 42 --output trace.csv` | Minute-by-minute delta updates. The CSV records returns, prices, volume, net hedge flow and log moneyness. |

These historical stage labels identify configurations of a shared engine. All three are available through `support/stage.py` in this directory. Use `experiment.py` for statistical estimates.

## Experiment

Each run has 100 agents and 1,560 minutes including a 390-minute burn-in. The design crosses five depths, two gamma signs and two hedge rules across 64 independent seeds, giving 1,280 runs. Another 64 runs validate the market without options. The two strategies share shocks within each seed, so each contrast has 64 independent observations. See the [protocol](docs/PROTOCOL.md), [market model](docs/MODEL.md), [literature and code](docs/SOURCES.md) and [search for existing implementations](docs/REPO_SEARCH.md).

## Results for v3

The hedging effect equals realized volatility (RV) with rebalancing minus RV with the opening hedge held fixed. We report individual 95% intervals and Holm-adjusted p-values. Intervals capture simulation uncertainty at the chosen parameters.

| Hypothesis | Estimate [95% CI] | Holm p | Interpretation |
|---|---|---:|---|
| H1. Short gamma, daily effect at 0.5× minus the effect at 2× | +0.0543 pp [0.0470, 0.0616] | 4.48×10⁻²² | Rebalancing raised daily RV by 0.0676 percentage points (pp) in the shallow market and 0.0133 pp in the deep market. |
| H2. Short gamma, change in that depth contrast from the penultimate to the final hour | +0.0297 pp [0.0175, 0.0419] | 0.00000833 | The effect rose from 0.0299 to 0.0613 pp at 0.5× and from 0.0055 to 0.0072 pp at 2×. |
| H3. Long gamma at 1×, share of pairs with lower daily RV | 11/64 = 17.2% [8.9%, 28.7%] | ≈1.00 | The data did not support a majority of decreases. The median change was +0.0085 pp. |

The original protocol gave H1 and H2 equal priority. The final report presents H1 as the principal hypothesis and H2 and H3 as auxiliary hypotheses. The three tests and their joint Holm correction remain unchanged. The H2 contrasts had skewness of 1.04. Their 95% bootstrap interval [0.0184, 0.0418] pp was close to the t interval. See [tests.json](results/tests.json) for test statistics, raw and adjusted p-values, sample sizes and intervals.

![Mean rebalancing effect at five market depths for both signs of dealer gamma](results/effects.png)

**Sensitivity.** Under short gamma, the mean daily effect declined as depth rose across the five levels (0.0676 → 0.0406 → 0.0292 → 0.0184 → 0.0133 pp). Under long gamma, the sign depended on depth. Trading against the previous move need not reduce the sum of squared subsequent returns. This model executes at the next auction price, assumes unlimited liquidity at session boundaries and uses a single strike. The design cannot isolate the contribution of each assumption to H3. [Depth estimates](results/sensitivity.csv) · [Run-level observations](results/replications.csv).

## How closely does v3 match SPY?

| One-minute sampling | SPY, 62 holdout sessions | Baseline without options | Short gamma with rebalancing at 1× |
|---|---:|---:|---:|
| Mean daily RV | 1.078% | 0.929% | 0.958% |
| Excess kurtosis of one-minute returns | 17.22 | 0.41 | 0.44 |
| Lag-one return autocorrelation | −0.002 | 0.133 | 0.230 |
| Lag-one autocorrelation of absolute returns | 0.236 | 0.060 | 0.099 |
| Minutes with absolute returns above three training standard deviations | 1.79% | 0.24% | 0.30% |

The model reproduces higher volatility near the open. First-hour and penultimate-hour RV were 0.484% and 0.362% in the baseline versus 0.574% and 0.370% in the SPY holdout. Calibration of intraday news partly explains this match. The model captures the broad scale of daily moves but understates extreme returns and volatility clustering. It also overstates one-minute return autocorrelation, which is close to zero for SPY. The simulations cannot estimate real crash probabilities or the impact of SPX dealers. [All comparisons](results/market_comparison.csv).

The simulator combines heterogeneous demand, endogenous prices, discrete trading and paired markets. [Buis et al.](https://doi.org/10.1016/j.jedc.2024.104880) use an order book. Here depth controls the slope of auction demand. Both models show higher volatility under short gamma but differ under long gamma at baseline depth. Numerical effect sizes are not directly comparable.

## Sources and interpretation

The implementation and review cite sources and formulas. The repository search covers the matches we found. We publish aggregate HistoricalData.net statistics and simulation results. The archive and minute returns remain in the local cache.

Holding other orders fixed, an extra order moves the price more at lower depth. H1 measures the cumulative effect of a sequence of trades. H2 also reflects changes in time to expiry, moneyness, estimated volatility and intraday news. It cannot isolate the effect of time to expiry alone.

A clean local checkout passed 11 tests. In the tested environment, rerunning with the saved calibration reproduced all five files in `results/` byte for byte. The historical topic reflects the initial research question. See `docs/PROTOCOL.md` for the exact test specifications.
