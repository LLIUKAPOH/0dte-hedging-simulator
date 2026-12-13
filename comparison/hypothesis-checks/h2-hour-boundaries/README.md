# How clock window boundaries change H2

**The conclusion H2 about the sign is retained. Numerical size is sensitive to boundaries.** At measurement steps of 1, 3, 5 and 15 minutes, the contrast is positive. At a 15-minute RV step, the transition from a full hour to three full 15-minute blocks reduces the score with a high score **+0.01630 to +0.00587pp**roughly 64%. The uncertainty interval for the direct rule difference is also entirely below zero.

In the frozen v5, dealers with negative gamma update the hedge every minute. Compared to holding the initial hedge inside the day. On each of them 256 previously studied seed 48000000–48000255 Calculate the increase to RV from hedge for each of the two hours. Then subtract the addition of the penultimate hour from the increase of the last hour. H2 shows how much pp this change is greater at a depth of 0.5× than at 2×. Three days after heating and all measurement phases are averaged within each seed. The unit of analysis is one scenario.

## Estimates under two boundary rules

All values in the table are given in pp RV intraday window. In brackets are indicated **Individual bilateral 95% t-intervals**. The confidence interval of the difference is obtained from direct pair changes on the same 256 paths.

| Step RV | Full/Equal coverage | H2 full hour | H2 by equal number of blocks | The equal shift − full |
|---:|---:|---:|---:|---:|
| 1 minute | 60/60 min | +0,04252 [0,03559; 0,04946] | Same assessment | 0 by definition |
| 3 minutes | 60/57 min | +0,04972 [0,04019; 0,05924] | +0,04396 [0,03547; 0,05245] | −0,00576 [−0,00798; −0,00354] |
| 5 minutes | 60/55 min | +0,03346 [0,02688; 0,04004] | +0,02458 [0,01982; 0,02934] | −0,00888 [−0,01170; −0,00606] |
| 15 minutes | 60/45 min | +0,01630 [0,01220; 0,02039] | +0,00587 [0,00441; 0,00732] | −0,01043 [−0,01373; −0,00713] |

The family of seven unique one-way H-tests2 more than zero, all corrected p ≤ 6.57·10⁻¹⁴. The family of the three bilateral checks compare the rules directly. Values of Holm-adjusted p for step shift 3, 5 and 15 minute 6.35·10⁻⁷, 6.18·10⁻⁹ and 6.18·10⁻⁹. Full accuracy of p and individual percentile intervals of 20,000 resamples of whole seed gives [scorecard](results/h2.csv).

**What changes at the borders.** The penultimate hour lasts from 14:00 to 15:00, the last - from 15:00 to 16:00 New York. Minutes within each hour are numbered from 0 before 59. Designation [(a,b) means that minutes from a to b−1 are included. For step k and phase q, the full rule saves an entire hour, limiting the extreme blocks to the beginning and end of the window. The equal rule for k>1 saves minutes [q, q+60−k) and leaves 60/k−1 blocks. From the beginning q minutes are excluded, from the end - k−q minutes. At k = 3, these are 19 complete blocks, at k = 5 - 11, at k = 15 - 3.

For example, in the last hour at k=15, q=0, 15:00–15:45 are taken into account, and the last 15 minutes before closing are excluded. At q=7, 15:07–15:52 is taken into account. At q=14, 15:14–15:59 is taken into account, the first 14 minutes and the last minute of the session are excluded. For the penultimate hour, the same displacements are obtained from 14:00. The last minute of each hour is excluded from the **everyone** phases. In Phase 0, even an entire extreme block is excluded to equalize the number of complete blocks in phases. [All phase table](results/phase_coverage.csv) It shows the boundaries included, the losses left and right, and the length of each block used. The H2 contraction characterizes both a shorter window and a choice of minutes within an hour. The two reasons cannot be separated by this contrast.

**Minute standard and literal rule of the project.** At k=1, the main test has a single phase with full coverage of 60=60. This consciously retains the original minute H2. A literal call to the old equal function would leave 59 full minutes, eliminating 14:59–15:00 and 15:59–16:00. The additional calculation for these 59 minutes gave H2 = +0.03899 [0,03264; 0,04534] pp The pair shift relative to the full hour was −0.00353 [−0,00484; −0,00223] pp These two lines are descriptive, without p-values.

## Reproduction and verification

[Plan](PLAN.md) recorded before equal blocks are calculated on the clock windows. In [phase-pair](data/phase_pairs.csv) All 50,176 seed combinations, depths, windows, steps, phases and rules are saved. In each row, the RV is fixed and active, averaged over three days. [Contrasts by seed](data/seed_h2.csv) It contains 1024 lines and allows you to reproduce all intervals and tests separately. The additional 59-minute version is marked as literal_equal_59. In results/h2.csv, the H2_7 family checks the value of H2, shift_3 is the direct rule difference; the descriptive lines correspond to the 59-minute diagnosis.

To start from the root of the project, use the v5 environment.

~~~sh
v5/.venv/bin/python -m unittest discover -s comparison/hypothesis-checks/h2-hour-boundaries
v5/.venv/bin/python comparison/hypothesis-checks/h2-hour-boundaries/run.py
v5/.venv/bin/python comparison/hypothesis-checks/h2-hour-boundaries/run.py --summary-only
~~~

The first team checks each of the 60 minutes with a separate single pulse in each phase and checks for compensation for two multidirectional movements. With full run-through, all phase RVs are further verified with independent calculation of block yields by subtracting accumulated log prices at the ends of blocks, absolute tolerance 10⁻¹³ pp All 8192 complete RV scores after phase averaging **precisely** It coincides with previously stored values [check-in](../h3-rv-report-check/window_pairs.csv). All four H2 scores for full, their individual 95% t-intervals and source p matched exactly with the [past-test](../h3-rv-report-check/hypotheses.csv). Families of amendments for the two tasks are different.

Additional independent verification is available to the team `v5/.venv/bin/python comparison/hypothesis-checks/h2-hour-boundaries/verify_v5.py`. The validator uses the canonical simulator v5.market.simulate_batch. When comparing all 100 352 The maximum absolute difference of the phase values of RV was 4.44·10⁻¹⁶ pp; for 2304 h2 seed — 5.55·10⁻¹⁶ pp
