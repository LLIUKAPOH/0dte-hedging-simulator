# How much the intraday dynamics of the simulator is similar to SPY

For an additional experiment, the duration of the activity periods of 30 minutes was selected. The model with this setting is closer to SPY in terms of how the relationship between the size of movements at intervals of 15-30 minutes is maintained. In January-March 2024, it still overstates the average daily RV and underestimates activity at the end of the session.

## What's tested

Background market, depth 1×, Options are off. All model scores were obtained on the same 512 new scenarios, three days after warming up. Each trading day contains 390 minutes. January–March 2024 is used for a single solution between two durations. All flow coefficients were received from April to June 2023.

| Indicator | SPY, April-June 2023 | SPY, July-Sen | SPY, Oct-Dec | SPY, January-March 2024 | Model, 15 minutes | Model, 30 minutes |
|---|---:|---:|---:|---:|---:|---:|
| Average daily RV, % | 0,588 | 0,555 | 0,596 | 0,494 | 0,586 | 0,584 |
| Correlation of sequential minute returns | −0,010 | −0,014 | −0,039 | +0,005 | −0,011 | −0,012 |
| Correlation of motion sizes after 1 minute | 0,129 | 0,111 | 0,131 | 0,134 | 0,130 | 0,126 |
| In 5 minutes | 0,108 | 0,093 | 0,093 | 0,086 | 0,095 | 0,102 |
| In 15 minutes | 0,081 | 0,076 | 0,074 | 0,066 | 0,054 | 0,074 |
| In 30 minutes | 0,077 | 0,057 | 0,058 | 0,065 | 0,021 | 0,039 |
| Share of daily sum of squares in the first 30 minutes, % | 13,87 | 15,14 | 12,49 | 12,42 | 13,40 | 13,40 |
| In the last 30 minutes, % | 8,44 | 9,53 | 7,98 | 11,92 | 8,27 | 8,36 |
| The ratio of five-minute RV to minute | 0,973 | 0,976 | 0,968 | 0,986 | 0,979 | 0,979 |

Motion Size – Module of minute log-yield after dividing by RMS of your own day. Correlation is calculated for all intraday pairs on this lag. Normation removes the difference in scale between days, but maintains a systematic difference in activity between opening time, mid-day and closing. The share of variance is the daily average share of the sum of the squares of returns. Five-minute RVs are averaged over five phases within a day.

**How the amendment was chosen.** On Q2, the deviations in the opening and closing shares were less than 0.6 pp, so no correction to the time of day profile was required. In the next two quarters, the correlation of the modules was found to decay too quickly. It is visible after removing the average half-hour profile. Prior to the next quarter’s results, one replacement was recorded – the time constant in AR(1) for news intensity and customer flow increased from 15 to 30 minutes. The auction and settlement of the delta are still on the minute grid. At Q1 2024, the correlation error at lag 30 decreased from 0.0431 to 0.0254 (by 41%). On lag 5, the gap increased by 0.0075, on lag 1 - by 0.0040. All the predetermined conditions for the adoption of the amendment are fulfilled. The Q1 period refers to the choice of settings and cannot be repeated as an independent confirmation of the selected option. [First plan](PLAN.md) and [comparisons of durations](PERSISTENCE_PLAN.md).

**That's still going away.** Average daily RV was about 18% higher than SPY in calm Q1 2024. Closing accounts for 8.36% of the daily amount of squares versus 11.92% for SPY this quarter. Movements over three RMS of the day in the model occur in 1.33% of minutes against 0.96-1.11% in four quarters. The coincidence of several characteristics of the background market limits the conclusions to the minute scale and verified periods. In comparison, there is no empirical estimate of the causal effect of hedge.

**What happened to the hypotheses?** In the previous 256 paired scenarios, all 12 major decisions after the Holm correction were retained. On the minute RV H1 was +0.02646 pp against +0.02745 at the previous duration, H2 - +0.02143 against +0.02335. In H3, the number of decreases at steps 1/3/5/15 minutes changed from 3/232/231/207 to 3/229/226/197.

## Materials and repetition

- [Final configuration](persistence_decision.json), [activity-multiplier](persistence.py), [Results of all four quarters with individual 95% intervals](persistence_validation.csv).
- [Background check before amendment](validation.csv), [share 13 half-hour](half_hours.csv), [dependency](adjusted_persistence.csv), [effect of changing duration on H1–H3](hedge_check.csv).
- [Coverage and origin of data](coverage_extended.json). The quarters comprise 61, 62, 62 and 61 full sessions, respectively. For SPY intervals are obtained by cyclic bootstrap blocks of five days, for the model - bootstrap whole scenarios, 2000 repetitions.
- From the root of the project in the environment v5 sequentially run `.venv/bin/python comparison/SPY-market-data/intraday-holdout-check/validate_clock.py`then `persistence.py` and `hedge_check.py` from the same directory by the same interpreter. For use in a new experiment, transfer the result `long_tapes(params, seeds, minutes=30)` in `paths`The parameters are in the final configuration.
