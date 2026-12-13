# Independent comparison of four schedules on v5

The plan is written before the new panel is calculated. The results of the old table and the 3/5 test at 1× are known. The main question is how often a three-minute hedge yields a lower daily RV than each of the other three schedules, and what is the average pair difference.

## Data and measurements

Take it 256 new seed 48000000–48000255. Check the absence of intersections with previously used scenarios. A 40-deep grid, v5 parameters and two gamma dealer signs are taken from h3-signed-rv-depth. Each scenario has five paths: fixed initial hedge and synchronous rebalancing once every 1, 3, 5 or 15 minutes from opening. Different modes and depths receive the same external shocks inside the seed. We compare modes only within one depth and one sign. Out of four days, we exclude the first.

For each path, consider a daily RV for log returns in increments of 1, 3, 5 and 15 minutes. Keep two estimates: full from opening (open) and average RV for all phases of the start of the countdown (pooled) on the same trajectory. Both include all 390 minutes of the session; the shifted grid has two shortened edge blocks. Average daily RVs and phases within each seed, as in h3-three-minute-replication. Step 1 has a single phase. Keep the paired values in all five ways. The statistical unit is seed.

## Basic Family and the Rule of Choice

For each combination of depth, gamma, step RV and watch, take three straight pair differences: RV hedge 3 min minus RV hedge 1, 5 and 15 minutes. Accurate double-sided sign test against 1/2 among non-zero pairs, p = 1 for all draws. One general Holm correction for 40 × 2 × 4 × 2 × 3 = 1920 tests, including matching clocks in step 1. Level 0.05. For each difference, we show the numbers of smaller, equal and large RVs, the average difference in pp, the frequency of strict win and loss by more than 0.01 pp, and the sign of a significant difference |meanness| < 0.01 pp This is a working descriptive threshold, with no separate decision on practical significance.

"3 minutes bypassed all" -- a significant majority in all three pairs in favor of 3 minutes. "The other interval is better" -- at least one of the three significantly beat 3 minutes, we list such intervals. The rest of the combination is “lack of data.” The rule checks the majority, not the average; for the results, we separately report the values and possible divergence of signs. Comparisons of alternatives are not included in this family. The lower RV among active modes is compatible with its increase relative to the fixed hedge.

## Monitoring and reconciliation

A separate secondary family from the 2560 The two-sided test compares each active mode to a fixed one. In HTML, we output the counters, the average difference, the individual 95% paired bootstrap interval of the average and Holm-adjusted p of this family. Common seed between cells does not add independent observations. The old results remain a separate sample. We compare the completeness of pairs, balances, the equality of minute RV for two variants of the clock, reading both samples in HTML and selected cells with CSV. We compare open and pooled classifications on 320 identical combinations. All depth intervals in the conclusions indicate only the verified points of the grid.
