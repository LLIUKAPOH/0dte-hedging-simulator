# RV sampling offsets and independent replication

At depth 1×, the direction of the result for minute-by-minute hedging held across all offsets of a five-minute grid. For five-minute hedging and 15-minute RV, shifting the sampling grid by just one minute changed the number of decreases from 0 to 255 out of 256. Prices, hedges and external news were identical.

## Sampling offsets at baseline depth

For each schedule, interval and offset, compare three-day mean RV with rebalancing against the fixed opening hedge. Each count gives strict decreases out of 256 pairs. The range spans counts across individual offsets. Averaging RV across offsets within each seed before comparing the two rules can produce a count outside this range. The main calculation covers the full day, including short blocks at the open and close.

| Hedge interval (min) | RV interval (min) | Offset 0 | Range across offsets | After averaging offsets | Mean ΔRV (pp) |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 4 | 4–4 | 4 | +0.04841 |
| 1 | 3 | 223 | 218–241 | 227 | −0.02439 |
| 1 | 5 | 228 | 213–247 | 229 | −0.01834 |
| 1 | 15 | 192 | 175–206 | 207 | −0.00402 |
| 3 | 1 | 3 | 3–3 | 3 | +0.02048 |
| 3 | 3 | 119 | 119–256 | 256 | −0.02243 |
| 3 | 5 | 256 | 256–256 | 256 | −0.02724 |
| 3 | 15 | 245 | 245–255 | 256 | −0.00919 |
| 5 | 1 | 1 | 1–1 | 1 | +0.01989 |
| 5 | 3 | 227 | 227–238 | 247 | −0.00976 |
| 5 | 5 | 215 | 215–256 | 256 | −0.01936 |
| 5 | 15 | 0 | 0–256 | 256 | −0.00919 |
| 15 | 1 | 2 | 2–2 | 2 | +0.01796 |
| 15 | 3 | 116 | 86–152 | 97 | +0.00192 |
| 15 | 5 | 176 | 176–232 | 197 | −0.00301 |
| 15 | 15 | 153 | 0–256 | 256 | −0.00847 |

For five-minute hedging and 15-minute sampling, offsets 0, 5 and 10 produced no decreases. The other 12 offsets gave 248–256 decreases each. Using equally many complete blocks again gave three zeros and 246–256 decreases elsewhere. The timing of observations relative to synchronized orders matters even within the day. With both intervals at 15 minutes the count ranged from 0 to 256. With one-minute hedging and 15-minute sampling, mean ΔRV across offsets was −0.00402 pp for the full day and −0.00811 pp for equal numbers of complete blocks. See [all offsets](phase_replication_offsets.csv).

## Independent random trajectories

In 256 new runs, all six prespecified directions remained significant after Holm correction. Two also exceeded 0.01 pp in the predicted direction in a significant majority of pairs. This daily RV threshold is a research convention and does not measure trading costs or profits. All rows use offset 0.

| Depth | Hedge interval (min) | RV interval (min) | Predicted direction | Pairs in that direction | Pairs exceeding 0.01 pp in that direction | Mean ΔRV (pp) |
|---:|---:|---:|---|---:|---:|---:|
| 1× | 1 | 1 | Increase | 254 | 210 | +0.046510 |
| 1× | 1 | 5 | Decrease | 228 | 205 | −0.018631 |
| 1× | 5 | 5 | Decrease | 227 | 0 | −0.000032 |
| 1× | 5 | 15 | Increase | 256 | 0 | +0.000156 |
| 6× | 1 | 1 | Decrease | 173 | 0 | −0.000439 |
| 6× | 5 | 1 | Increase | 181 | 0 | +0.000457 |

Each seed contributes one observation. Eight of 12 one-sided exact tests remained significant at 5% after Holm correction. The [replication table](phase_replication_fresh.csv) gives p-values, exact intervals for proportions and individual 95% bootstrap intervals for means. New shocks test replication within v5 under the same parameters. Earlier seeds and offset ranges provide descriptive evidence.

## Materials and reproduction

The [plan](PLAN-phase.md) specifies the six directions, two thresholds and boundary rules. See [RV by offset and seed](phase_replication_offsets_raw.csv) and [new pairs](phase_replication_fresh_raw.csv). In the offset data, `pooled` averages offsets within a seed, `full` covers minutes 0–390 and `equal` uses the same number of full blocks per offset. Checks reject missing or duplicate combinations. Offset 0 reproduced the earlier 256 seeds for 1-, 5- and 15-minute schedules and the fixed hedge within 10⁻¹³ pp. Synthetic tests cover all 24 interval–offset combinations under both boundary rules.

From the root of the project with v5 environment, execute the following commands.

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-clock-checks/phase_replication.py --workers 2
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-clock-checks/phase_replication.py --summary-only
~~~
