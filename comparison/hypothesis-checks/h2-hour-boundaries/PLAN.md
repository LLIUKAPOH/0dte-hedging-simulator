# Time limits and H2 check

Before the first calculation of equal full blocks, the clock RV fixes the protocol. Results for full hours on these trajectories are already known from h3-rv-report-check. It's a measurement test on the same paths. Parameters of simulator v5 frozen. 256 seed 48000000 before 48000255, negative gamma, D=0.5 D=2, synchronous hedge every minute and control with a fixed initial hedge. In all modes and depths inside the seed, the same external shocks. The first session is discarded; the remaining three sessions are averaged equally.

## Two ways of calculating

In both hours we use a local minute u from 0 to 59. Penultimate hour [270.330) corresponds to 14:00–15:00, last [330.390) — 15:00-16:00 New York time. Steps k=1.3.5.15 minutes; phases q=0, ...,k−1. The daily indicator of the window is equal to 100 × the root of the sum of squares of the block log returns. For each path, windows and phases, we first average the RV by three days. Then average the resulting RVs over all phases within the seed and mode.

- Full uses all 60 minutes. To the internal counts with the remainder q in modulus k, the beginning and end of the hour are added. At q>0, the two extreme blocks have a length of q and k−q.
- equal at k>1 leaves in each phase 60/k−1 complete blocks of length k. Minutes saved [q, q+60−k). Excluded [0.q. and [q+60−k.60), i.e. q minutes at the beginning and k−q minutes at the end. At q=0, we discard the last full block. This is a phase comparison rule. For k=1, there are no short blocks, so both estimates use all 60 minutes.

There is no duration rationing. Equal values for 57, 55 or 45 minutes are measured in pp. RV of the corresponding segment. The difference in the rules may depend on the reduction of the duration, and on the selection of minutes by the hour. The project does not identify these causes independently.

## Contrasts and tests

Within seed and rules C, we define E(D,W,C) as the difference between dynamic and fixed modes. Then H2(C) = [E(0,5,last,C) − E(0,5,previous,C)] − [E(2,last,C) − E(2,previous,C)]. A positive mean H2 means that the change in effect from the penultimate hour to the last is greater at 0.5×. Separately, for each seed, we calculate H2(equal) − H2(full). The phases, days, depths and two rules of one seed are dependent.

One family checks H2>0 with one-sided t-test pairs of 256 seed. Seven unique estimates are common for k=1 and both for k=3.5.15. Holm's general amendment is seven p, family level is 5%. The second family consists of three two-sided t-tests on pair shifts equal−full-k=3.5.15, the correction of Holm by three p at 5%. The same zero for k = 1 is not tested. For all estimates, we report average, individual bilateral 95% t-intervals, and for sensitivity testing, individual percentile 95% bootstrap intervals of 20,000 resamples of whole seed with a fixed generator. Intervals are not simultaneous.

Publish both paired RVs for each phase, depth, window and seed, averaged phase values of H2 by seed, and a description of the gaps for each phase. Verify each full phase-averaged window with the previous window_pairs.csv and each H2 score with hypotheses.csv. A separate check builds block yields from the cumulative price; synthetic examples confirm the inclusion of minutes and processing of boundaries.

## Clear minute reconciliation

In the previous daytime study code, phase_replication.mean_session_rv also drops the last minute when literally calling equal with k=1. The basic minute standard of the present study intentionally uses 60=60 and retains the original H2. Prior to launch, we separately add the descriptive version literal_equal_59: [0.59) in both hours, without 14:59-15:00 and 15:59-16:00. Keep its initial phase RV, H2 and pair difference from full together with individual intervals. For this additional diagnosis, the p-value is not calculated; both planned families retain sizes 7 and 3.
