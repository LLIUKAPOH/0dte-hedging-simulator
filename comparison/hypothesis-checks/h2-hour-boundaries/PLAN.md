# H2 and the boundaries of the final two hours

The full-hour results on these paths were known before we specified the equal-block comparison. Use the same 256 v5 seeds (48,000,000–48,000,255) as in [the RV study](../h3-rv-report-check/). With negative dealer gamma, compare synchronous minute-by-minute rebalancing against the fixed opening hedge at depths 0.5× and 2×. Share external shocks across all four runs within a seed. Discard the first session and give the next three equal weight. Vary only the construction of returns within each hour.

## Windows and offsets

Use zero-based, half-open minute ranges. The penultimate hour [270, 330) runs from 14:00 to 15:00 New York time. The final hour [330, 390) runs from 15:00 to 16:00. In each hour reset the local clock to u = 0, …, 59. For sampling interval k ∈ {1, 3, 5, 15} minutes use offsets q = 0, …, k − 1.

- **Full hour.** Include the endpoints 0 and 60 and every internal boundary with u ≡ q (mod k). A nonzero offset gives first and last blocks of q and k − q minutes.
- **Equal blocks.** For k > 1, retain [q, q + 60 − k), giving 60/k − 1 complete blocks. Exclude [0, q) and [q + 60 − k, 60). At q = 0, discard the final full block. For k = 1, both rules retain all 60 minutes.

Within each window and offset, compute `100 × sqrt(sum(r²))` from nonoverlapping block log returns. Average across the three measured days, then across offsets within each seed and rule. Equal blocks cover 57, 55 or 45 minutes for k = 3, 5 or 15. We do not rescale RV for duration. Differences can reflect both the shorter window and the selection of minutes.

## Contrasts and tests

For each seed and rule define E(D,W) as rebalanced RV minus fixed-hedge RV. Let `C(D) = E(D, last) − E(D, previous)`. H2 tests whether the mean of `C(0.5) − C(2)` is positive. Also compute the within-seed difference between equal-block and full-hour H2 contrasts.

Use 256 independent paired seeds. The first family contains seven one-sided t-tests of H2, one shared estimate at k = 1 and both rules at k = 3, 5 and 15. The second contains three two-sided paired t-tests of equal minus full at k = 3, 5 and 15. The difference is identically zero at k = 1. Apply Holm’s correction separately to the two families at 5%. Report means, individual two-sided 95% t intervals and 95% percentile bootstrap intervals from 20,000 resamples of whole seeds with a fixed generator.

Save paired RVs by offset, depth, window and seed, plus seed-level H2 contrasts and the minutes omitted at each offset. Reconcile full-hour results with `window_pairs.csv` and `hypotheses.csv`. Check block returns independently using cumulative prices and verify boundary handling on synthetic paths.

## Additional one-minute diagnostic

The original daytime routine `phase_replication.mean_session_rv` drops the final minute under a literal application of the equal-block rule at k = 1. Our main comparison uses all 60 minutes. The separate descriptive variant `literal_equal_59` keeps [0, 59) in both hours, omitting 14:59–15:00 and 15:59–16:00. Save RV, H2, the paired difference from the full hour and individual intervals. This diagnostic has no p-value and leaves both test families unchanged.
