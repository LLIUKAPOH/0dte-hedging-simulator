# Comparison of models and additional experiments

## Sections

- [Market Depth and the News Intensity](depth-and-news/)
- [Hedging frequency and RV sampling](hedge-frequency-and-rv/)
- [Tests of H1–H3 and intraday windows](hypothesis-checks/)
- [Price trajectories and dealer positions](dealer-hedging/)
- [SPY data and market calibration](SPY-market-data/)

## Find an experiment

| Question | Plans, calculations and results |
|---|---|
| Which market properties from Lectures 11 and 12 does v5 reproduce? | [Kurtosis, autocorrelations, leverage, volume, SPY comparison, disabling mechanisms and 2,305 sessions](SPY-market-data/course-validation/README.md). |
| Do the H1–H3 decisions survive changes in aggregate dealer exposure? | [Six sizes, two series of 128 scenarios, 36 tests with Holm total correction](hypothesis-checks/h123-position-size/README.md) |
| How does H1 vary across five position sizes? | [325 to 1,300 options, 128 common scenarios and five paired tests](hypothesis-checks/h1-position-size/README.md). |
| How much of the minute-level RV difference comes from reversals? | [Decomposition into 256 paired scenarios](hedge-frequency-and-rv/h3-reversal-contribution/README.md). |
| How sensitive is the current-price delta rule to hedge timing? | [Synchronous and Distributed Dealer Schedules](hedge-frequency-and-rv/h3-current-schedule-phases/README.md). |
| How much of H1 follows from price impact alone? | [Six Tests of Basic V5](hypothesis-checks/six-defense-checks/README.md)including ambiguity of the auction and joint depth intervals. |
| What changes when liquidity falls, strikes vary or orders face price limits? | [Four Tests of Basic V5](hypothesis-checks/four-market-checks/README.md). |
| Do the intraday patterns match SPY in later quarters? | [Checking the duration of the periods of activity and stability of H1–H3](SPY-market-data/intraday-holdout-check/README.md). |
| Which findings survive recalibration to SPY minute returns? | [H1–H3, stress tests and separate intraday clustering check](hypothesis-checks/spy-recalibrated/README.md). |
| How close are the minute-level statistics to SPY? | [Calibration of daily RV and two minute correlations, transfer between quarters](SPY-market-data/minute-moment-calibration/README.md). |
| Does H3 depend on the price used to compute delta? | [Double check of two rules on minute and five minute RV](hedge-frequency-and-rv/h3-current-auction/README.md). |
| How robust is the current-price rule to changes in trader mix, exposure and timing? | [40 depths, four hedge frequencies, four RV steps, position sizes, news and 18 eligible agent settings](hedge-frequency-and-rv/h3-current-auction-stress/README.md). |
| Does the advantage of three-minute hedging survive averaging over offsets? | [Two samples of 256 scenarios, 40 depths, both gamma signs](hedge-frequency-and-rv/h3-phase-cohort-check/README.md). The reference tables are: [pre-opening sample](hedge-frequency-and-rv/h3-signed-rv-depth/README.md) and [new sample with two counting methods](hedge-frequency-and-rv/h3-schedule-grid-replication/README.md). |
| How do agent composition and behavior affect H1–H3? | [Market Size, Liquidity, Aggressiveness and Memory chartists](hypothesis-checks/agent-population-behavior/README.md). |
| Does intraday news seasonality explain H2? | [Smooth profile and rearrangement of the last hours](hypothesis-checks/h2-news-seasonality/README.md). |
| Does H2 depend on how returns align with hour boundaries? | [The boundaries of two clock windows](hypothesis-checks/h2-hour-boundaries/README.md), [check the initial H1–H3 and their sensitivity to the RV step](hypothesis-checks/h3-rv-report-check/README.md). [Separate experience with time before expiry](hypothesis-checks/h2-expiry-clock/README.md) Changes the delta dealer's calculation. |
| How does RV change with a fixed number of call buyers? | [Third tab of the interactive table, 1,920 comparisons](dealer-hedging/fixed-count-rv/README.md) |
| What if some dealers buy calls and others sell them? | [Random composition of positions, mutual compensation and spaced hedge](dealer-hedging/mixed-dealer-gamma/README.md). |
| How is trading P&L distributed across agents? | [Results of the Groups, Individual Agents and Their Strategies](dealer-hedging/agent-pnl/README.md). |
| How far apart do paired prices move when hedging stops? | [Distance between pair prices and stop hedge from current state](dealer-hedging/h3-price-paths/README.md). |
| How do return sampling and synchronized hedging interact? | [Frequency hedge](hedge-frequency-and-rv/h3-frequency/README.md), [step](hedge-frequency-and-rv/h3-rv-sampling/README.md), [hourly shifts and spaced trades](hedge-frequency-and-rv/h3-clock-checks/README.md), [Replication of a three-minute hedge at a depth of 1×](hedge-frequency-and-rv/h3-three-minute-replication/README.md). |
| Where do significant changes first appear on the depth grid? | [Reference thresholds](depth-and-news/h3-depth/README.md), [thresholds in other scenarios](depth-and-news/h3-depth-replication/README.md), [different frequencies of hedge at minute RV](hedge-frequency-and-rv/h3-frequency-depth/README.md), [depth and step of RV measurement](hedge-frequency-and-rv/h3-rv-depth/README.md). |
| How quickly do prices respond to news? | [Calibration of news price reaction for v5 according to SPY](SPY-market-data/news-response-calibration/README.md), [Speed and amplitude of news](depth-and-news/h3-factorial/README.md), [It's a comparison at different depths](depth-and-news/h3-depth-factorial/README.md), [single-moment](depth-and-news/h3-impulse/README.md). |
| Which market data informed the calibration? | [Pilot at second and minute SPY prices](SPY-market-data/spy-second-pilot/README.md). |
| Which stylized facts about daily returns does v5 reproduce? | [Six checks on annual trajectories](SPY-market-data/daily-stylized-facts/README.md). |

Each study’s `PLAN.md` records the method. Its `README.md` explains the results and links to the paired observations and reproduction commands. See the [comparison script](compare.py) and [cross-version contrasts](contrasts.csv).

## Results v3, v4-daily and v4

Training and model selection – only 64 SPY sessions, July–September 2022, simulations without options. In v4-daily, the daily volatility and scale of the news has been changed. When you go from v4-daily to v4, only the distribution of the public minute changes (Gaussian → standardized Student t(5)). Fundamentalists, clients, hedge and auction rules are the same. The base market and the hypothesis model are evaluated separately.

## How closely the baseline matches SPY

New sample: January–March 2023, 62 full SPY sessions (24,180 minutes), no night jumps. In each simulation, there are 192 sessions after warming up. The “3σ of your day” threshold takes into account the scale of each day separately; therefore, the indicator is sensitive to the shape of tails inside the day. Detailed criteria and exceptions to [protocol](../v4/docs/VALIDATION_PLAN.md).

| Indicator | SPY | v3 | v4-daily | v4 |
|---|---:|---:|---:|---:|
| Average daily RV | 0,893% | 0,929% | 0,899% | 0,901% |
| Daily RV Spread (SD/Mean) | 30.7% | 3.6% | 26.1% | 26.6% |
| Proportion of minutes with movement >3σ of your day | 1,175% | 0,495% | 0,515% | 1,043% |
| Proportion of minutes with movement >3σ of the whole series | 1,530% | 0,528% | 0,907% | 1,267% |
| Excess of one-minute returns | 5,37 | 0,41 | 1,42 | 6,50 |
| Minute autocorrelation of yields | 0,015 | 0,133 | 0,155 | 0,155 |
| Minute autocorrelation of absolute returns | 0,229 | 0,060 | 0,151 | 0,147 |

Interday volatility has become closer to the market already at the Gaussian stage. After normalization in the day, the tails remained too thin; t(5) markedly reduces this gap. The improvement depends on the metric: the final excess is higher than the observed, the clustering of volatility is weaker than the real one, and the correlation of neighboring yields is inflated and further from SPY than that of v3. The absolute value of the correlation of the modules is slightly worse than the intermediate stage. Estimates are descriptive, one test quarter. [Full values](../v4/results/external_validation.csv).

## Hedging effects

The versions use the same metrics, depths, dealer rules and 64 seeds. The daily state uses a separate random stream. Transforming the shared Gaussian shocks to Student t shocks preserves their ranks and signs. Positive H1 and H2 contrasts indicate a stronger hedging effect at lower depth. Intervals quantify variation across simulated scenarios.

| Verification | v3 | v4-daily | v4 (95% CI) | Change v4−v3 [Couple bootstrap 95%] |
|---|---:|---:|---:|---:|
| H1, all day, pp | 0,0543 | 0,0665 | 0,0667 [0,0565; 0,0770] | +0,0124 [0,0061; 0,0191] |
| H2, last hour gain, pp | 0,0297 | 0,0362 | 0,0365 [0,0225; 0,0505] | +0,0068 [−0,0010; 0,0147] |
| H3, proportion of stabilized pairs | 11/64 | 11/64 | 13/64 [11,3%; 32,2%] | +3.1 pp [−4,7; 10,9] |

H1 and H2 stay positive and significant after the Holm correction. Most of the change in the point estimates occurs in v4-daily. The confidence interval for the change in H2 across versions includes zero. None of these versions supports H3.

The table of cross-version contrasts is reproduced from the root of the project in an environment with dependencies from the [v4/requirements.txt](../v4/requirements.txt).

~~~sh
python comparison/compare.py v3/results v4-daily/results v4/results comparison/contrasts.csv
~~~

When running each version independently, neighboring folders are not used. [Numerical cross-version differences](contrasts.csv) · [All tests v3](../v3/results/tests.json) · [v4-daily](../v4-daily/results/tests.json) · [v4](../v4/results/tests.json).

## Additional experiments on v5

The [interactive depth explorer](hedge-frequency-and-rv/h3-rv-depth/Depth%20and%20hedging.html) covers both gamma signs at 40 depths and hedge and sampling intervals of 1, 3, 5 and 15 minutes. See the [paired data and code](hedge-frequency-and-rv/h3-signed-rv-depth/README.md).
