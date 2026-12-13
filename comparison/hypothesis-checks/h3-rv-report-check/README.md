# How the initial conclusions are maintained when changing the step RV

On 256 scenarios v5, the previous minute measurement was reproduced. With a negative gamma, the minute-by-minute hedge increased daily RV more strongly in the small market. The difference increased by the last hour. With positive gamma and baseline depth, only 6 of the 256 scenarios yielded a decrease in minute RV. When measured at longer intervals, the same hedge and the same prices yielded a decline in most scenarios.

| Step RV, mine | H1, daily effect contrast, pp | H2, the contrast of the increase in effect to the last hour, pp. | H3, number of decreases at 1× | Mean Δ H3, pp | Declines greater than 0.01 pp |
|---:|---:|---:|---:|---:|---:|
| 1 | +0,06336 | +0,04252 | 6/256 | +0,04158 | 0/256 |
| 3 | +0,16882 | +0,04972 | 235/256 | −0,02698 | 224/256 |
| 5 | +0,09538 | +0,03346 | 234/256 | −0,01971 | 214/256 |
| 15 | +0,03742 | +0,01630 | 205/256 | −0,00458 | 71/256 |

All indicators use phase averaging of RVs within scenarios. At one minute, the phase is singular. In all rows, dealers update the hedge every minute. One scenario is the average over three trading days, with common external shocks for active and fixed strategies. The original 64 scenarios at minute RV gave H1 = +0.06207, H2 = +0.03670 pp, H3 = 1/64. For the new 256 individual 95% intervals were [0,05819; 0,06853] pp for H1, [0,03559; 0,04946] pp for H2 and [0,86%; 5,03%] for H3's share. Under the Holm General Amendment, 12 check-in1 H2 supported on all four steps, H3 step-by-step 3, 5, 15. In the previous production, H3's claim of most minute RV decreases again does not receive support.

For example, at one-minute returns at a depth of 0.5× hedge added to the daily RV an average of 0.07186 pp, at 2× – 0.00850 pp Their difference gives H1. At the same depths, the increase from the penultimate hour to the last was 0.04484 and 0.00232 pp, respectively. The difference gives H2. Indicators of clock windows are expressed in pp hourly RV. The column of a small practical boundary in the table is descriptive. This decrease at 15 minutes occurs in 71 of the 256 scenarios, although any decrease occurs in 205.

## Direct repetition of schedule comparisons

A total of 320 cells of two independent samples of 256 scenarios were compared when RV is counted from the opening. In each sample, the same Holm correction over 960 schedule comparisons of 3 minutes at intervals of 1, 5, 15 minutes. For 255 cells, the classification coincided. In 3 cells, the three-minute schedule bypassed all alternatives in both samples - in all three cases, gamma positive, a five-minute RV sampling interval, depth 0.5×, 0.75× or 1×. In 193 cells, both samples found at least one more effective alternative; in 59, the data was insufficient in both. Of the 65 changes, 64 are from an uncertain outcome to the advantage of at least one alternative. With negative gamma, depth 0.5× and step RV 3 minutes, the advantage over the 15-minute hedge was observed in 175/256 old pairs and 157/256 new pairs. Adjusted p changed from 0.00000164 to 0.07597. The advantage over 1 and 5 minutes remained.

These 320 comparable cells refer to the synchronous hedge and measurement from the opening. The grid of the new sample with both variants of the watch forms a separate previously tested family of watches 1920 direct comparisons. The whole old grid doesn't have grades for averaged phases. The daily outcomes of the new sample were known prior to this test; hourly contrasts are counted here.

[Plan](PLAN.md) · [12 H1–H3 tests at intervals and p](hypotheses.csv) · [Window and depth scores](window_effects.csv) · [Paired RVs by scenarios](window_pairs.csv) · [Direct comparisons of both samples](open_direct.csv) · [Comparison of 320 classifications](open_winners.csv)

Launch from the root of the project:

~~~sh
v5/.venv/bin/python comparison/hypothesis-checks/h3-rv-report-check/run.py
~~~

The script compares the original minute daily and both hourly RVs on two control seeds with the file values v5/results/replications.csv. On all new scenarios and four steps 6144 The daily RV values are checked against the stored full panel to absolute tolerance 10⁻¹³ pp Save 9216 A couple of window values. Schedule comparison conditions are reconstructed from the original CSVs of two independent samples.
