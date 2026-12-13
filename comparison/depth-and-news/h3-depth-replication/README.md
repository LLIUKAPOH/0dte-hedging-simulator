# Rechecking H3 thresholds on new paths

The same cells are used in all cells 256 New independent seed 44000000–44000255; none of the former 64 Seed's not used. In the pair, dynamic and fixed modes use common external shocks. The first day is excluded, the next three are averaged inside the run. All economic parameters are taken from frozen v4/v5. The grid v4 includes 28 levels (local step 0.05×), v5 – 40 (step 0.125×). Total 17,408 pairs, 34,816 trajectories. Repeated use of one seed at different depths does not increase the statistical n above 256.

| Version | Old landmark, result on new seed | First majority on the shallow grid | The first significant level on a small grid | Median ΔRV on it, pp |
|---|---|---|---|---:|
| v4 | 1,75×: 183/256, 71.5% [65,5%; 76,9%] | 1,45×: 137/256 | 1.60×: 161/256, Holm-adjusted p 0.00078 | −0,00215 |
| v5 | 6×: 174/256, 68.0% [61,9%; 73,6%] | 3,50×: 130/256 | 4.50×: 157/256, Holm-adjusted p 0.00575 | −0,00036 |

The main result of replication is that on old landmarks stabilization still occurs in most pairs. If you keep the previous 14 depths per version, and the previous amendment on 28 tests, the first statistically supported points remain 1.75× and 6×. With a total of 68 cells of the refined grid, the previous points - 1.55× (152/256, p=0.0517) and 4.375× (151/256, p=0.0747) - do not yet pass α=0.05. Support is maintained at all subsequent audited levels. A separate check of the pre-named two points with Holm at two p gives p < 0.000001 for each. Confidence intervals of shares in the table refer to individual points.

Dividing into four groups of the same size shows the sensitivity of the numerical result to seed at n=64: on the old grid, the first significant level of v4 is 1.75/1.75/2/1.75; v5 is 6/8/8/ 8. Therefore, especially for v5, distinguish between the reproducibility of the effect itself and the reproducibility of the number of the first significant point. The test threshold varies with grid and power; H3 tests the proportion of negative effects, not the magnitude of the average economic benefit.

[All depths](summary.csv) · [Checking old landmarks](anchors.csv) · [The old grid with n=256](old_grid_256.csv) · [First points on groups and grids](cutoffs.csv) · [Schedule](h3_depth_replication.png) · [Plan to run](PLAN.md).

Reproduction from the root of the repository:

~~~sh
for version in v4 v5; do
  for block in 1 2 3 4; do
    "$version/.venv/bin/python" comparison/depth-and-news/h3-depth-replication/run.py "$version" "$block"
  done
done
v5/.venv/bin/python comparison/depth-and-news/h3-depth-replication/summarize.py
v5/.venv/bin/python comparison/depth-and-news/h3-depth-replication/plot.py
~~~
