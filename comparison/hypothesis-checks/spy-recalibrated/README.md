# H1–H3 after SPY calibration

At the April–June 2023 settings, H1 and H2 are stored on all four steps of RV measurement. When measured minutely, their sizes decreased by 43% and 34%, respectively. For the H3 in the baseline setting, the answer is the same: a positive gamma and a minute-by-minute hedge at the past price give the most reductions in the RV steps of 3, 5 and 15 minutes. In a minute step, a decrease occurs in 2 out of 256 pairs.

## Main results

Hedge every minute. H1 measures how much stronger the hedge at negative gamma increases the daily RV in the small market (0.5×) compared to the deep market (2×). H2 measures the same difference for an increase from the penultimate hour to the last. For H3, take a positive gamma, a depth of 1×, and consider scenarios with less RV than a fixed hedge. Average values are given in pp RV of the corresponding window.

| Step RV | H1, initial → quarterly | H2, initial → quarterly | H3, decreases from 256, initial → quarterly | Average change in RV at H3, quarterly |
|---:|---:|---:|---:|---:|
| 1 minute | +0,06336 → +0,03591 | +0,04252 → +0,02803 | 6 → 2 | +0,03176 |
| 3 minutes | +0,16882 → +0,10648 | +0,04972 → +0,03379 | 235 → 219 | −0,01269 |
| 5 minutes | +0,09538 → +0,05982 | +0,03346 → +0,02316 | 234 → 220 | −0,00943 |
| 15 minutes | +0,03742 → +0,02411 | +0,01630 → +0,01089 | 205 → 202 | −0,00170 |

At minute measurement, the pair change H1 equally −0.02745 pp (individual) 95% interval −0.02966 before −0.02525), H2 — −0.01449 pp (from −0.01763 before −0.01136). Both changes are subject to the Holm Amendment. On a five-minute RV, H3 still has the most declines, but the average difference is already below the operating threshold of 0.01 pp. A decrease above the threshold was given by 164 of 256 pairs against 214 in the original v5.

## Why check the dynamics inside the day

In the quarterly setting, calm and stormy days are well separated. After rationing each session to its own RMS, the correlation of modules of neighboring minute returns is still small. For an individual experience, the overall stream of news and customers gets periods of increased and decreased activity with a fading time of 15 minutes. In the SPY Q2 option-free market, there are four options. To control, the same 390 activity multipliers in each day are randomly rearranged. Number, options, hedge and auction rules are the same.

| 256 Scenarios of Comparison | Daytime RV | Correlation of one-minute returns | Module correlation | Correlation of modules after day normalization |
|---|---:|---:|---:|---:|
| SPY, 61 session | 0,588% | −0,0097 | 0,1867 | 0,1293 |
| Quarterly setup | 0,610% | −0,0073 | 0,2055 | 0,0375 |
| Adjustment with periods of activity | 0,601% | −0,0089 | 0,1956 | 0,1328 |
| Same multipliers at random | 0,599% | −0,0087 | 0,1157 | 0,0465 |

With a closer to SPY intraday dynamics, the minute H1 is +0.02745 pp, H2 +0.02335 pp. Decreases in H3 in steps 1/3/5/15 minutes, respectively 3/232/231/207 of 256. All 12 basic solutions coincide with the quarterly setting. The difference between the two settings involves changing the activity spread between days needed to align with the data. For H1, at a minute’s step, such a co-change is substantial (−0.00846 pp, corrected p < 0.001).

Permutation of only the order of the factors yielded minute H1 +0.02476 pp and H2 +0.01952 pp; in a five-minute step, H3 yielded 239 decreases instead 231. None of the 12 straight "ordered activity minus mixed" differences passed Holm's correction. This limits the output to one mechanism and one model sample. Calibration used aggregates of a known quarter, data on actual dealer positions and the market effect of hedge were not included in it.

## Stress tests withstood the hypothesis

- **H1.** In all 24 additional settings and all RV steps, the direction was preserved and corrected. The number, composition, windows and reaction strength of agents, news, option position, seasonality and delta hours varied.
- **H2.** The positive contrast persisted in all 19 initial agent settings, including the base, and at even news intensity throughout the day (+0.0275 pp in the minute step). When the dealer prior to closing puts in the calculation of delta at least 120 The contrast on the minute step is equal to −0.0008 pp 95% interval −0.0020 before +0.0004. In this stress, support disappears at all four steps. This indicates the role of the expiry approximation in the hedge formula.
- **H3.** Of the 288 comparisons of non-basic scenarios (24 × 3 hypotheses × 4 steps) with respect to the original v5, two solutions have changed. With 20 fundamentalists and 40 chartists at steps 3 and 5 minutes, the previous 154 and 156 reductions were 140 and more 143. Most of the sample remained, but after the correction, support for the hypothesis disappeared. In the direct pair comparison, the change in the share between the models in these two cells also did not pass the correction. With 10 fundamentalists and 50 chartists, half the power of news or a dual option position, H3 was no longer supported at any point in both the original and quarterly model. If the group volumes are restored for the 10/50 composition, then 218 decreases again in the five-minute step.
- **Three minutes of hedge and five minutes of measurement.** At 1× from the previous delta, 256 decreases remained with positive gamma (−0.01585 pp on average) and 0 with negative (+0.02212 pp). For positive gamma, three minutes bypassed the intervals of 1/5/15 at all five tested depths from 0.5× to 1.5×. Nana 1× mean-gain 1/5/15 compiled 0.00642 / 0.00465 / 0.01442 pp
- **The current auction price.** By 1×, with a positive gamma and minute-by-minute hedge, the minute RV was down 256 of 256 pairs (−0.06419 pp). In position +1300 once-in 15 grew up in minutes 253 of 256 (+0.01468 pp. On a five-minute RV at the current delta, the minute-by-minute hedge was more often 1× and 2× ahead of the three-minute one. At 3.125×, the three-minute advantage observed in the original model became uncertain. At 6× and 12× it is preserved, but the average gain for a minute hedge is less than 0.0001 pp. Overall, the three-minute selection was classified in 115 of 120 depth, delta, gamma, and RV pitch slices. The correction is applied within the selected grid of ten depths.

## Data and reproduction

[Plan](PLAN.md) It's fixed before the calculations. All configurations are compared on the same 256 seed of the previous H3, separately from the selection. Each RV is averaged in phases within a day and three days within a seed. In the main family — 12 checks for each model, in the family of stress — 288, in direct comparison of schedules 360. For H1/H2, a paired t-test for seed contrasts is used, for H3, an accurate sign test is used. To change the percentage of decreases between settings, an accurate test for non-matching pairs was used. The decision threshold is 5% after the Holm correction. The intervals in the tables are individual, the normal approximation of the paired difference of shares is given separately from the exact test. Stress and schedule results are calculated for initial and quarterly settings; the additional mechanism of intraday activity is tested on baseline H1–H3.

- [Basic assessments and stresses](hypotheses.csv), [Direct changes between models](paired_changes.csv).
- [Schedules against fixed hedge](schedule_vs_fixed.csv), [three minutes against each interval](schedule_direct.csv), [depth-selection](schedule_winners.csv), [current price versus past](current_minus_lag.csv).
- [Parameters of intraday activity](intraday_fit.json), [minute reconciliations and background characteristics](audit.json), [Checking individual values from the v5 archive](archive_check.json).
- Paired RVs are stored in primary_*.npz along the axes of “scenario setting, market (sign and depth), step RV, window, hedge mode, seed”. In grid_*.npz, the array rv has axes "depth, rule and sign, schedule, step RV, seed"; rare_large - "fixed/current, step RV, seed". Inside the files, signatures and seed numbers are recorded.
- From the root of the project run `.venv/bin/python comparison/hypothesis-checks/spy-recalibrated/run.py`. Project dependencies and a C++17 compiler are required for an existing price solver. [Trajectory calculation](paths.py), [pairing](run.py), [statistics and archival reconciliations](calibrated_results.py).
