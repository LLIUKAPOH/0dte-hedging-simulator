# Why the rate of stabilization decreased with positive gamma

At D = 1 with positive gamma, each of 64 seeds (20261122–20261185) compares minute hedging with a fixed opening hedge. E is rebalanced minus fixed daily RV, in pp, averaged over three days after warm-up. Stabilization means E < 0. We reused shocks within each pair and ran 512 simulations (64 × 2 × 4) without recalibration. The original v4 and v5 settings reproduced the release estimates by seed within 1e−12 pp.

| Setting | Immediate news absorption | Amplitude | Stabilizations | Mean E, pp | Median E, pp |
|---|---:|---:|---:|---:|---:|
| v4 | 77.10% | 1.09395 | 13/64 | +0.03032 | +0.01043 |
| Faster response only | 91.94% | 1.09395 | 3/64 | +0.03879 | +0.02067 |
| Lower amplitude only | 77.10% | 0.98748 | 9/64 | +0.03763 | +0.01659 |
| v5 | 91.94% | 0.98748 | 1/64 | +0.04515 | +0.02602 |

At baseline amplitude, a faster response alone reduced the stabilization share by 15.625 pp. At the original response speed, reducing amplitude alone lowered the share by 6.25 pp. The respective changes in mean E were +0.00847 and +0.00731 pp.

## Exploratory exact paired test

For each seed we compared stabilization indicators (E < 0). A gain means that stabilization occurred only after the change. A loss means it occurred only before the change. The two-sided exact McNemar test compares gains with losses. Unchanged pairs remain in the denominator for shares. With no changes we use p = 1. The sample and engine settings are unchanged.

| Change relative to v4 at D = 1 | Gains / losses | Difference in shares, pp [95% CI] | Exact p | Holm-adjusted p |
|---|---:|---:|---:|---:|
| Speed up the reaction | 0 / 10 | −15.63 [−28.51; −0.33] | 0.00195 | 0.00781 |
| Reduce the amplitude | 0 / 4 | −6.25 [−16.64; +5.22] | 0.125 | 0.250 |

Holm correction covers five additional comparisons at D = 1, comprising four single-parameter changes and the joint transition from v4 to v5. Faster response at the original amplitude is significant. The four losses from lower amplitude alone are inconclusive. Across all four single-factor contrasts and 14 depths, Holm-adjusted p-values for the two rows become 0.0664 and 1.000. [All five comparisons](exact_pairs.csv) · [Depth grid](../h3-depth-factorial/exact_pairs.csv)

For gains and losses among all 64 seeds we calculate 97.5% Clopper–Pearson intervals and subtract opposite bounds. This gives conservative coverage of at least 95% per contrast. The initial descriptive intervals use 20,000 percentile bootstrap draws of whole seeds. With four losses, the bootstrap interval of −12.50 to −1.56 pp understates uncertainty for significance testing. The interaction across the four regimes remains descriptive. [Paired bootstrap contrasts](contrasts.csv)

Of 13 negative v4 pairs, four changed sign with either intervention alone, six changed only with faster response or both changes and two changed only under the joint intervention. One pair stabilized under all four settings. The other 51 showed higher RV throughout. There were no ties.

## Diagnostics of the mechanism

For one minute, r denotes the return under rebalancing and f its fixed-hedge counterpart. The hedge contribution h to the auction log return equals net hedge flow divided by the aggregate demand slope. Other orders contribute u = r − h on the rebalanced path. The following identity holds daily.

    RV_dynamic − RV_frozen = 100 × [Σ h² + 2Σ hu + Σ(u²−f²)] / (||r||₂ + ||f||₂).

Compute each component using its daily denominator before averaging over days and seeds. The first term captures squared hedge impact. The second measures reinforcement or offset within the same minute. The third reflects changes in other trades along diverging paths. This accounting identity cannot establish separate causal effects.

Across 64 seeds, the cross term rose from −0.00483 to +0.01106 pp, the squared term rose by 0.00143 pp and the path contribution fell by 0.00248 pp. Among the 12 pairs that changed sign, the mean cross term **remained negative** but its magnitude fell from 0.01499 to 0.00466 pp. Mean E rose from −0.00422 to +0.00465 pp. Dealers always use the preceding auction price. Under the fixed hedge, lag-one return autocorrelation fell from 0.155 to 0.041 with faster response alone, to 0.136 with lower amplitude alone and to 0.029 in v5. Weaker momentum could explain the smaller offset, though other mechanisms may also contribute.

From the project root run `v5/.venv/bin/python comparison/depth-and-news/h3-factorial/run.py`. The script uses the unchanged v5 engine and rewrites only this study’s tables. [Estimates](summary.csv) · [Sign changes](transitions.csv) · [Paired contrasts and intervals](contrasts.csv) · [Seed results](seeds.csv).
