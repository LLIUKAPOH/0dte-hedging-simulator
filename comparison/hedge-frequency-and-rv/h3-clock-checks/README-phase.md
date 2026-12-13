# Influence of Measurement Clocks and Verification on New Trajectories

At a base depth of 1×, the result for a minute-by-minute hedge is resistant to a five-minute grid shift. With a hedge every 5 minutes and measuring an RV every 15 minutes, a grid shift of just a minute changes the number of declines from 0 to 255 of the total 256. The same prices, hedges, and external news flow give different estimates at different timestamps.

## Displacement of observations at baseline depth

For one schedule, step, and phase, count the average daily RV over three days in each of the two modes. Decrease means a strictly smaller RV in dynamic hedge mode. In the table, each counter from 256. In the range column, the minimum and maximum number of reductions among phases are selected. When averaging, first we average RV for each seed over all phases, then compare the modes, so this counter can go beyond the range. The main option takes into account the entire trading day at any phase, including the intervals between the opening or closing and the nearest mark.

| hedge, mine | Step RV, mine | Phase 0 | Phase range | After phase averaging | Average Δ after averaging, pp |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 4 | 4–4 | 4 | +0,04841 |
| 1 | 3 | 223 | 218–241 | 227 | −0,02439 |
| 1 | 5 | 228 | 213–247 | 229 | −0,01834 |
| 1 | 15 | 192 | 175–206 | 207 | −0,00402 |
| 3 | 1 | 3 | 3–3 | 3 | +0,02048 |
| 3 | 3 | 119 | 119–256 | 256 | −0,02243 |
| 3 | 5 | 256 | 256–256 | 256 | −0,02724 |
| 3 | 15 | 245 | 245–255 | 256 | −0,00919 |
| 5 | 1 | 1 | 1–1 | 1 | +0,01989 |
| 5 | 3 | 227 | 227–238 | 247 | −0,00976 |
| 5 | 5 | 215 | 215–256 | 256 | −0,01936 |
| 5 | 15 | 0 | 0–256 | 256 | −0,00919 |
| 15 | 1 | 2 | 2–2 | 2 | +0,01796 |
| 15 | 3 | 116 | 86–152 | 97 | +0,00192 |
| 15 | 5 | 176 | 176–232 | 197 | −0,00301 |
| 15 | 15 | 153 | 0–256 | 256 | −0,00847 |

With hedging once every 5 minutes and a 15 minute RV sampling interval, all three phases multiples of five (0, 5, 10) yielded 0 reductions. Each of the other 12 ranged from 248 to 256. When incomplete intervals are excluded, the same three zeros are obtained and 246-256 for the remaining phases. The shift of labels against the background of synchronous auction and dealer bidding matters inside the day. This diagnoses clock sensitivity in v5. The hedge of 15 minutes at 15 minutes also gives from 0 to 256 depending on the displacement. For the minute-by-minute hedge and step of 15 minutes, the exclusion of boundaries noticeably changes size: for the full day after the phase averaging, the average difference is −0.00402 pp, for the same number of complete blocks −0.00811 pp Full distribution for both conventions is available in [offset-table](phase_replication_offsets.csv).

## Independent random trajectories

In the new 256 runs, all six pre-selected destinations passed the Holm correction. Two were also tested to exceed the 0.01 pp threshold in most runs. This is the chosen research threshold for daytime RV. Market costs and economic gains were not measured in this metric. In all the lines here, phase 0.

| Depth | hedge, mine | Step RV, mine | Waited | Steam this way | Steam further than 0.01 pp this way | Average Δ, pp |
|---:|---:|---:|---|---:|---:|---:|
| 1× | 1 | 1 | growth | 254 | 210 | +0,046510 |
| 1× | 1 | 5 | drop-off | 228 | 205 | −0,018631 |
| 1× | 5 | 5 | drop-off | 227 | 0 | −0,000032 |
| 1× | 5 | 15 | growth | 256 | 0 | +0,000156 |
| 6× | 1 | 1 | drop-off | 173 | 0 | −0,000439 |
| 6× | 5 | 1 | growth | 181 | 0 | +0,000457 |

All tests take into account one statistical unit per seed. Eight of the twelve one-sided precision tests passed the Holm General Amendment 5%. Values p, individual exact intervals for shares and individual 95% bootstrap intervals for averages are given in [full replication table](phase_replication_fresh.csv). Common parameters and one model are retained. Success on new external shocks assesses the transfer within v5. The results on the old seed and the conclusion about phase ranges are descriptive.

## Materials and reproduction

[Plan before launch](PLAN-phase.md) It defines six directions, two thresholds and rules of borders. Save [RV values for all displacements by seed](phase_replication_offsets_raw.csv) and [pairings of the new sample](phase_replication_fresh_raw.csv). In phase CSV, the value `pooled` It is the phase average within seed. `full` covers a session from 0 to 390, `equal` It takes the same number of full blocks in each phase. Missing or repetitive combinations are not allowed. Zero phases of the previous 256 seed at intervals 1/5/15 and in fixed control reproduced from the old file with absolute tolerance 10⁻¹³ pp Both boundary processing methods are independently verified on synthetic arrays of all 24 step and phase combinations.

From the root of the project with v5 environment, execute the following commands.

~~~sh
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-clock-checks/phase_replication.py --workers 2
v5/.venv/bin/python comparison/hedge-frequency-and-rv/h3-clock-checks/phase_replication.py --summary-only
~~~
