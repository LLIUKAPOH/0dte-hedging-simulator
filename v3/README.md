# The Impact of Short-Dated Option Hedging on the Stability of an Agent-Based Market

A general market research simulator with a minute auction, European call expiring at the end of each session, and the price affected by executed bids. One engine serves control, dynamic hedging, and all depth levels. Scale and intraday news profile priced at minute prices SPY, ETF on S&P 500. The optional portfolio and depth are given scenarioly. The credibility of the findings is limited by this market.

## Starting from a clean repository

The verified environment is Python 3.12. Commands run from the root.

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python experiment.py
~~~

The experiment by default uses versioned units, new downloads do not require. Results are written in results/. For independent verification, you can specify another folder: `python experiment.py --output /tmp/finmath-rerun`. For recalibration from the source, perform `python support/calibration.py --holdout-facts`. You will need an internet or local source archive. Conditions of access and definition of metrics in [description](data/README.md).

## Versions and short run

| Tag Git | Team team | What can I check? |
|---|---|---|
| v1-market | `python support/stage.py 1` | Clearing and return of price to fundamental valuation, noise and trend orders. The optional position is zero. |
| v2-static | `python support/stage.py 2` | Buy/sell option, initial hedge, expiry and cash result. The static hedge is executed by a separate block at the current price, so with this assumption the intraday path coincides with v1. |
| v3-study | `python support/stage.py 3 --seed 42 --output trace.csv` | The delta is counted every minute. In CSV, you can trace the request of dealers, volume, price and distance from strike. |

Tags fix verified **single-core configuration** and available at the team stage. Estimates are calculated through experiment.py. All three versions are available from the last tag.

## Experiment

Each scenario has 100 agents, 1,560 minutes, including 390 minutes of warm-up, 64 independent repeats. The scheme is five depths × two gamma × two modes. A total of 1,280 runs in the experiment, with another 64 base runs used to test the market without options. Within each seed, the same external shocks are fed into both strategies. Thus, for each statistical contrast, there are 64 independent observations. Details: [fixed-plan](docs/PROTOCOL.md), [model](docs/MODEL.md), [literature and code](docs/SOURCES.md), [search for ready implementations](docs/REPO_SEARCH.md).

## What happened?

A positive effect means that rebalancing has increased realized volatility relative to the preservation of the original hedge. Below are the individual 95% intervals and p after the Holm correction. Intervals describe the uncertainty of the simulation at the selected parameters.

| Verification | The effect [95% DI] | Scorr. p | Interpreting |
|---|---|---:|---|
| H1. Negative gamma, effect per day at a depth of 0.5 minus effect at a depth of 2 | +0.0543 pp [0,0470; 0,0616] | 4,48×10⁻²² | The hedge update increased daily volatility by 0.0676 pp in the shallow market and by 0.0133 pp in the deep. |
| H2. Same depth difference to change effect from penultimate hour to last | +0.0297 pp [0,0175; 0,0419] | 0,00000833 | At a depth of 0.5, the effect increased from 0.0299 to 0.0613 pp, at a depth of 2 from 0.0055 to 0.0072 pp. |
| H3. Positive gamma at base depth: the proportion of pairs with a decrease in daily volatility | 11/64 = 17.2% [8,9%; 28,7%] | ≈1,00 | The prediction of a decline in most runs is not confirmed. Median change was +0.0085 pp |

H1 and H2 are equivalent. For H2, contrast sampling is asymmetric (asymmetry 1.04); 95% bootstrap interval [0,0184; 0,0418] Gives a close assessment. Full statistics, baseline and adjusted p, sample sizes and intervals: [tests.json](results/tests.json).

![Average rebalancing effect on the five depths and signs of the final option position](results/effects.png)

**Sensitivity.** With negative gamma, the average effect per day decreases at all five depth levels: 0.0676 → 0.0406 → 0.0292 → 0.0184 → 0.0133 pp With a positive gamma, the sign of the average effect depends on the depth. The opposite direction of the dealer’s order in relation to the past price movement does not in itself guarantee a smaller amount of squares of subsequent returns. This model uses a discrete execution at the next price, unlimited liquidity at session boundaries and a single strike. The contribution of these assumptions to H3 is not separately identified. [All depth assessments](results/sensitivity.csv) · [Data for each run](results/replications.csv).

## How typical is the market

| On the same minute grid | SPY, 62 deferred sessions | Base market without options | Negative gamma with rebalancing, depth 1 |
|---|---:|---:|---:|
| Average daily realized volatility | 1,078% | 0,929% | 0,958% |
| Excess of one-minute returns | 17,22 | 0,41 | 0,44 |
| Correlation of Neighboring Minute Returns | −0,002 | 0,133 | 0,230 |
| Correlation of Neighbouring Return Modules | 0,236 | 0,060 | 0,099 |
| Proportion of minutes with movement of more than three learning σ | 1.79% | 0.24% | 0.30% |

The simulator reproduces a more volatile opening: in the base model RV of the first hour 0.484% versus 0.362% in the penultimate hour; on the delayed SPY - 0.574% versus 0.370%. Part of this overlap is due to the calibration of the intraday news profile. The scale of daytime movements is comparable, but the rare extreme movements and stability of volatility spikes are markedly underestimated by the model. The predictability of the sign of the next minute return is also overstated compared to the near-zero autocorrelation SPY. It is not possible to use the results as an estimate of the probability of a real crash or the effect of real SPX dealers. [All comparisons](results/market_comparison.csv).

For agent simulators, the structure is typical: heterogeneous demand, endogenous price, discrete trades, comparison of parallel markets. In [The nearest model is Buis et al.](https://doi.org/10.1016/j.jedc.2024.104880) The order book is used, whereas here the depth sets the tilt of the demand curves in the minute auction. Increased volatility in negative gamma is consistent in direction; for positive gamma at base depth, the result is different. The numerical effects between the models are directly incomparable.

## Origins

Sources and formulas are listed next to implementation and in the review. The list of studied repositories is limited to the found matches. Historical data aggregates with historicalData.net attribution and the results of own simulation are saved. The source archive and a number of minute returns remain in the local cache.

For the interpretation of H1 and H2, it is essential that in clearing, one additional order, all other things being equal, shifts the price more at a lower depth. The experiment measures the cumulative effect of the sequence of executions. The difference between hours includes the impact of time to expiry, the distance of price from strike, the current volatility estimate, and the news profile. It does not identify the contribution of the expiration of time alone.

Short reproducibility check: 11 tests were taken on a clean local copy, then a rerun with saved calibration reproduced all five output files in results/bytes per byte in the verified environment. The historical description of the topic fundamentally reflects the initial formulation. The exact specifications of the final tests are given in PROTOCOL.md.
