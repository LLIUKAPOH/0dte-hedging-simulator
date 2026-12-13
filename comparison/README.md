# Model comparisons and additional experiments

The final v5 report treats H1 (daily RV and depth) as the principal hypothesis. H2 (the change near the close) and H3 (the frequency of RV reductions under long gamma) are auxiliary hypotheses. The original protocol gave H1 and H2 equal priority. The hypotheses and their tests are unchanged.

## Sections

- [Market depth and news intensity](depth-and-news/)
- [Hedging frequency and RV sampling](hedge-frequency-and-rv/)
- [Tests of H1–H3 and intraday windows](hypothesis-checks/)
- [Price trajectories and dealer positions](dealer-hedging/)
- [SPY data and market calibration](SPY-market-data/)

## Find an experiment

| Question | Plans, calculations and results |
|---|---|
| Which market properties from Lectures 11 and 12 does v5 reproduce? | [Kurtosis, autocorrelation, leverage, trading volume, SPY benchmarks, mechanism checks and 2,305-session runs](SPY-market-data/course-validation/README.md). |
| Do the H1–H3 decisions survive changes in aggregate dealer exposure? | [Six exposure levels, two cohorts of 128 scenarios and a single Holm correction across 36 tests](hypothesis-checks/h123-position-size/README.md) |
| How does H1 vary across five position sizes? | [325 to 1,300 underlying units, 128 shared scenarios and five paired tests](hypothesis-checks/h1-position-size/README.md). |
| How much of the minute-level RV difference comes from reversals? | [Decomposition across 256 paired scenarios](hedge-frequency-and-rv/h3-reversal-contribution/README.md). |
| How sensitive is the current-price delta rule to hedge timing? | [Synchronous versus staggered dealer schedules](hedge-frequency-and-rv/h3-current-schedule-phases/README.md). |
| How much of H1 follows from price impact alone? | [Six v5 checks including order replay, auction ambiguity and simultaneous intervals across depths](hypothesis-checks/six-defense-checks/README.md). |
| What changes when liquidity falls, strikes vary or orders face price limits? | [Four additional v5 checks](hypothesis-checks/four-market-checks/README.md). |
| Do the intraday patterns match SPY in later quarters? | [Duration of intraday activity and stability of H1–H3](SPY-market-data/intraday-holdout-check/README.md). |
| Which findings survive recalibration to SPY minute returns? | [H1–H3, stress tests and a separate check of intraday clustering](hypothesis-checks/spy-recalibrated/README.md). |
| How close are the minute-level statistics to SPY? | [Daily RV and two one-minute autocorrelations across quarters](SPY-market-data/minute-moment-calibration/README.md). |
| Does H3 depend on the price used to compute delta? | [Previous-price and current-price delta with one- and five-minute RV](hedge-frequency-and-rv/h3-current-auction/README.md). |
| How robust is the current-price rule to changes in trader mix, exposure and timing? | [40 depths, four hedge frequencies, four sampling intervals, exposure, news and 18 eligible agent configurations](hedge-frequency-and-rv/h3-current-auction-stress/README.md). |
| Does the advantage of three-minute hedging survive averaging over offsets? | [Two cohorts of 256 scenarios, 40 depths and both gamma signs](hedge-frequency-and-rv/h3-phase-cohort-check/README.md). See the [earlier cohort sampled from the open](hedge-frequency-and-rv/h3-signed-rv-depth/README.md) and [newer cohort under both sampling conventions](hedge-frequency-and-rv/h3-schedule-grid-replication/README.md). |
| How do agent composition and behavior affect H1–H3? | [Population size, liquidity, trading intensity and chartist memory](hypothesis-checks/agent-population-behavior/README.md). |
| Does intraday news seasonality explain H2? | [A flat news profile and a swap of the final two hours](hypothesis-checks/h2-news-seasonality/README.md). |
| Does H2 depend on how returns align with hour boundaries? | [Two hourly windows](hypothesis-checks/h2-hour-boundaries/README.md), [H1–H3 across RV sampling intervals](hypothesis-checks/h3-rv-report-check/README.md) and [time to expiry in the dealer’s delta calculation](hypothesis-checks/h2-expiry-clock/README.md). |
| How does RV change with a fixed number of call buyers? | [Third tab of the interactive table, 1,920 comparisons](dealer-hedging/fixed-count-rv/README.md) |
| What if some dealers buy calls and others sell them? | [Random dealer positions, offsetting exposures and staggered hedging](dealer-hedging/mixed-dealer-gamma/README.md). |
| How is trading P&L distributed across agents? | [P&L by group, agent and strategy](dealer-hedging/agent-pnl/README.md). |
| How far apart do paired prices move when hedging stops? | [Paired price paths after freezing the hedge at its current level](dealer-hedging/h3-price-paths/README.md). |
| How do return sampling and synchronized hedging interact? | [Hedge frequency](hedge-frequency-and-rv/h3-frequency/README.md), [RV sampling](hedge-frequency-and-rv/h3-rv-sampling/README.md), [offsets and staggered trades](hedge-frequency-and-rv/h3-clock-checks/README.md), [replication of three-minute hedging at 1×](hedge-frequency-and-rv/h3-three-minute-replication/README.md). |
| Where do significant changes first appear on the depth grid? | [Baseline thresholds](depth-and-news/h3-depth/README.md), [replication with fresh scenarios](depth-and-news/h3-depth-replication/README.md), [hedge schedules at one-minute sampling](hedge-frequency-and-rv/h3-frequency-depth/README.md), [depth and RV sampling intervals](hedge-frequency-and-rv/h3-rv-depth/README.md). |
| How quickly do prices respond to news? | [SPY calibration of the v5 news response](SPY-market-data/news-response-calibration/README.md), [speed and amplitude of news transmission](depth-and-news/h3-factorial/README.md), [sensitivity to market depth](depth-and-news/h3-depth-factorial/README.md), [single news impulse](depth-and-news/h3-impulse/README.md). |
| Which market data informed the calibration? | [Pilot study using one-second and one-minute SPY prices](SPY-market-data/spy-second-pilot/README.md). |
| Which stylized facts about daily returns does v5 reproduce? | [Six checks on year-long simulated paths](SPY-market-data/daily-stylized-facts/README.md). |

Study plans describe the design. The README files link to results, paired observations and reproduction commands. See the [comparison script](compare.py) and [cross-version contrasts](contrasts.csv).

## Comparing v3, v4-daily and v4

Calibration and model selection used 64 SPY sessions from July–September 2022 and simulations without options. The v4-daily release changed daily volatility dynamics and news amplitude. Moving from v4-daily to v4 changed only the distribution of one-minute public news shocks from Gaussian to standardized Student’s t with five degrees of freedom. Fundamentalist demand, client orders, dealer hedging and auction rules remained unchanged. We evaluated the option-free market separately from the hedging experiments.

## How closely the baseline matches SPY

The holdout covers 62 full SPY sessions (24,180 minutes) from January–March 2023, excluding overnight returns. Each simulated sample contains 192 sessions after burn-in. Measuring extreme returns against each day’s own standard deviation captures intraday tail behavior. The [protocol](../v4/docs/VALIDATION_PLAN.md) describes the criteria and exclusions.

| Indicator | SPY | v3 | v4-daily | v4 |
|---|---:|---:|---:|---:|
| Average daily RV | 0.893% | 0.929% | 0.899% | 0.901% |
| Daily RV coefficient of variation (SD/mean) | 30.7% | 3.6% | 26.1% | 26.6% |
| Minutes with absolute returns above 3 daily σ | 1.175% | 0.495% | 0.515% | 1.043% |
| Minutes with absolute returns above 3 full-sample σ | 1.530% | 0.528% | 0.907% | 1.267% |
| Excess kurtosis of one-minute returns | 5.37 | 0.41 | 1.42 | 6.50 |
| Lag-one autocorrelation of one-minute returns | 0.015 | 0.133 | 0.155 | 0.155 |
| Lag-one autocorrelation of absolute one-minute returns | 0.229 | 0.060 | 0.151 | 0.147 |

With Gaussian shocks, v4-daily already brought day-to-day variation in RV closer to SPY. Within-day tails remained too thin until the switch to Student’s t shocks narrowed the gap. In v4, excess kurtosis exceeds the SPY value, volatility clustering remains weaker and one-minute return autocorrelation is further from SPY than in v3. Absolute-return autocorrelation is slightly further from SPY than in v4-daily. These descriptive comparisons cover one holdout quarter. [Full results](../v4/results/external_validation.csv).

## Hedging effects

The three versions share metrics, depths, dealer rules and 64 seeds. Daily activity uses a separate random stream. Transforming common Gaussian shocks into Student’s t shocks preserves signs and ranks. H1 compares daily hedging effects at 0.5× and 2× depth. H2 compares changes in those effects from the penultimate to the final hour. Intervals describe variation across simulated scenarios.

| Hypothesis | v3 | v4-daily | v4 [95% CI] | Change from v3 to v4 [paired bootstrap 95% CI] |
|---|---:|---:|---:|---:|
| H1, all day, pp | 0.0543 | 0.0665 | 0.0667 [0.0565, 0.0770] | +0.0124 [0.0061, 0.0191] |
| H2, change in the hourly depth contrast, pp | 0.0297 | 0.0362 | 0.0365 [0.0225, 0.0505] | +0.0068 [−0.0010, 0.0147] |
| H3, pairs with lower daily RV under long gamma | 11/64 | 11/64 | 13/64 [11.3%, 32.2%] | +3.1 pp [−4.7, 10.9] |

H1 and H2 stay positive and significant after the Holm correction. Most of the change in the point estimates occurs in v4-daily. The confidence interval for the change in H2 across versions includes zero. None of these versions supports H3.

Run the following command from the repository root with the dependencies in [v4/requirements.txt](../v4/requirements.txt).

~~~sh
python comparison/compare.py v3/results v4-daily/results v4/results comparison/contrasts.csv
~~~

Each model version can also run independently of the others. [Cross-version differences](contrasts.csv) · [Tests for v3](../v3/results/tests.json) · [v4-daily](../v4-daily/results/tests.json) · [v4](../v4/results/tests.json).

## Additional experiments on v5

The [interactive depth explorer](hedge-frequency-and-rv/h3-rv-depth/Depth%20and%20hedging.html) covers both gamma signs at 40 depths and hedge and sampling intervals of 1, 3, 5 and 15 minutes. See the [paired data and code](hedge-frequency-and-rv/h3-signed-rv-depth/README.md).
