# How closely does the simulator reproduce intraday SPY dynamics?

The follow-up experiment selected a 30-minute activity decay time. It brings the persistence of absolute returns at lags of 15–30 minutes closer to SPY. In January–March 2024 the model still overstates mean daily RV and understates activity near the close.

## Design

Both option-free markets use depth 1×, the same 512 fresh scenarios and three 390-minute sessions after warm-up. We estimated flow coefficients from April–June 2023 and used January–March 2024 once to choose between the two decay times.

| Indicator | SPY, April-June 2023 | SPY, July–Sept | SPY, Oct-Dec | SPY, January-March 2024 | Model, 15 minutes | Model, 30 minutes |
|---|---:|---:|---:|---:|---:|---:|
| Average daily RV, % | 0.588 | 0.555 | 0.596 | 0.494 | 0.586 | 0.584 |
| Lag-one minute-return autocorrelation | −0.010 | −0.014 | −0.039 | +0.005 | −0.011 | −0.012 |
| Normalized absolute returns, lag 1 min | 0.129 | 0.111 | 0.131 | 0.134 | 0.130 | 0.126 |
| Lag 5 min | 0.108 | 0.093 | 0.093 | 0.086 | 0.095 | 0.102 |
| Lag 15 min | 0.081 | 0.076 | 0.074 | 0.066 | 0.054 | 0.074 |
| Lag 30 min | 0.077 | 0.057 | 0.058 | 0.065 | 0.021 | 0.039 |
| Share of daily sum of squares in the first 30 minutes, % | 13.87 | 15.14 | 12.49 | 12.42 | 13.40 | 13.40 |
| In the last 30 minutes, % | 8.44 | 9.53 | 7.98 | 11.92 | 8.27 | 8.36 |
| Ratio of five-minute to one-minute RV | 0.973 | 0.976 | 0.968 | 0.986 | 0.979 | 0.979 |

We divide each minute log return by that day’s root mean square (RMS) return and take its absolute value. Correlations use all within-session pairs at the given lag. This removes daily scale differences while retaining systematic intraday patterns. Variance shares average the fraction of daily squared returns in each window. Five-minute RV averages five offsets within each day.

**Selection.** In Q2 the opening and closing shares differed by less than 0.6 pp, so we retained the time-of-day profile. Over the next two quarters, absolute-return autocorrelation decayed too fast even after removing the average half-hour profile. Before examining Q1 2024 we specified one change, increasing the AR(1) time constant for news intensity and client flows from 15 to 30 minutes. Auctions and delta updates remain on a one-minute grid. In Q1 the lag-30 error fell from 0.0431 to 0.0254 (41%). The gap grew by 0.0075 at lag 5 and by 0.0040 at lag 1. The change met all selection criteria. Q1 served for selection and cannot independently confirm the chosen setting. [Original plan](PLAN.md) · [Decay-time comparison](PERSISTENCE_PLAN.md).

**Remaining discrepancies.** Mean daily RV exceeded SPY by about 18% in the quiet first quarter of 2024. The final 30 minutes accounted for 8.36% of daily squared returns versus 11.92% for SPY. Moves exceeding three daily RMS units occurred in 1.33% of simulated minutes versus 0.96–1.11% across the four quarters. The comparison covers minute data in these periods and cannot identify the causal effect of hedging.

**H1–H3.** The 256 paired scenarios retained all 12 decisions after Holm correction. At one-minute sampling H1 was +0.02646 pp versus +0.02745 pp with the previous decay time. H2 was +0.02143 versus +0.02335 pp. For H3 the counts of decreases at 1, 3, 5 and 15 minutes changed from 3/232/231/207 to 3/229/226/197.

## Data and reproduction

- [Final configuration](persistence_decision.json), [activity-multiplier](persistence.py), [Results of all four quarters with individual 95% intervals](persistence_validation.csv).
- [Initial diagnostics](validation.csv), [13 half-hour shares](half_hours.csv), [adjusted persistence](adjusted_persistence.csv), [effect of decay time on H1–H3](hedge_check.csv).
- [Data sources and coverage](coverage_extended.json). The quarters contain 61, 62, 62 and 61 full sessions. We used 2,000 bootstrap draws of circular five-day blocks for SPY and of complete scenarios for the model.
- Activate the v5 environment and run `python comparison/SPY-market-data/intraday-holdout-check/validate_clock.py` from the project root. Then run `persistence.py` and `hedge_check.py` from the same experiment directory. For new runs, pass the output of `long_tapes(params, seeds, minutes=30)` to `paths` with the final parameters.
