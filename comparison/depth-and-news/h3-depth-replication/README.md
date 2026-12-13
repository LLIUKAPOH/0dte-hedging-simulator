# Rechecking H3 thresholds on new paths

Every configuration uses the same 256 independent seeds (44000000–44000255), separate from the original 64. Within each pair the two rules share shocks. We discard day one and average the next three days. Economic parameters remain fixed at v4 and v5 values. The v4 grid covers 28 depths with a local increment of 0.05×. The v5 grid covers 40 with a local increment of 0.125×. This gives 17,408 pairs and 34,816 paths. Reusing seeds across depths leaves the sample size at 256 per comparison.

| Version | Original depth, new seeds | First majority on refined grid | First significant depth on refined grid | Median ΔRV there, pp |
|---|---|---|---|---:|
| v4 | 1.75×: 183/256, 71.5% [65.5%; 76.9%] | 1.45×: 137/256 | 1.60×: 161/256, Holm-adjusted p 0.00078 | −0.00215 |
| v5 | 6×: 174/256, 68.0% [61.9%; 73.6%] | 3.50×: 130/256 | 4.50×: 157/256, Holm-adjusted p 0.00575 | −0.00036 |

Both original reference depths still show majority stabilization. With the original 14 depths per version and Holm correction over 28 tests, support still starts at 1.75× and 6×. On the 68-cell refined grid, the points just before the first significant depths fall short of α = 0.05 in both versions, at 1.55× (152/256, p = 0.0517) and 4.375× (151/256, p = 0.0747). Support continues at all higher tested depths. Testing only the two prespecified reference depths gives Holm-adjusted p < 0.000001 for each. The intervals for proportions are pointwise.

Four equal groups illustrate sampling variability at n = 64. On the original grid, the first significant depths were 1.75/1.75/2/1.75× in v4 and 6/8/8/8× in v5. The broad effect replicates more reliably than the first significant depth, which depends on the grid and statistical power. H3 measures the proportion of negative effects. Economic magnitude requires a separate estimate.

[All depths](summary.csv) · [Original reference depths](anchors.csv) · [The old grid with n=256](old_grid_256.csv) · [Thresholds by group and grid](cutoffs.csv) · [Plot](h3_depth_replication.png) · [Study plan](PLAN.md).

Run the following commands from the repository root.

~~~sh
for version in v4 v5; do
  for block in 1 2 3 4; do
    "$version/.venv/bin/python" comparison/depth-and-news/h3-depth-replication/run.py "$version" "$block"
  done
done
v5/.venv/bin/python comparison/depth-and-news/h3-depth-replication/summarize.py
v5/.venv/bin/python comparison/depth-and-news/h3-depth-replication/plot.py
~~~
