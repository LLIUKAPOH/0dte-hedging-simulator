# What changes when dealers hold opposite gamma positions?

We draw a position sign for each of 20 dealers and hold absolute sizes fixed. Dealers trading the same series at the same time face the same delta. When delta changes by d, a dealer with signed position u orders −u·d shares. **Net order flow depends on the sum of signed positions.** Gross dealer turnover depends on the sum of absolute positions. Substantial trading can leave the price unchanged.

## Baseline comparison

At depth 1× with baseline news, dealers hedge every 3 minutes. Daily RV uses five-minute returns averaged across offsets. Mean daily RV with a fixed hedge is 1.01885%. Differences are rebalanced minus fixed RV in percentage points (pp). Positive values indicate higher RV.

| Probability of long gamma per dealer | Decreases / increases / ties | Mean difference | Decreases / increases over 0.01 pp |
|---|---:|---:|---:|
| 0% | 0 / 256 / 0 | +0.03686 | 0 / 256 |
| 25% | 2 / 254 / 0 | +0.01771 | 0 / 204 |
| 50% | 125 / 129 / 2 | −0.00013 | 23 / 18 |
| 75% | 254 / 2 / 0 | −0.01500 | 198 / 0 |
| 100% | 256 / 0 / 0 | −0.02706 | 256 / 0 |

At 50/50, the pointwise 95% interval for the mean difference was −0.00106 to +0.00081 pp (Holm-adjusted p = 0.789). At 25% and 75%, both adjusted p-values were below 0.001. Under 50/50, RV fell for all 125 portfolios with positive net weight, rose for all 129 with negative net weight and tied in two neutral cases. Absolute changes exceeded 0.01 pp in 41 of 256 scenarios.

## Sensitivity

- At 50/50 the absolute mean effect stayed below 0.01 pp in 191 of 192 combinations (4 depths × 3 news intensities × 4 hedge schedules × 4 RV intervals). The exception involved 0.5× depth, 0.5× news and one-minute hedging and sampling. The mean was +0.01057 pp, the median +0.00104 and 137/256 pairs showed increases. The pointwise 95% interval [0.00667, 0.01446] includes the threshold. This exception emerged from a grid search. Mean differences between three-minute hedging and each alternative at 50/50 ranged from −0.00579 to +0.00225 pp.
- With three-minute hedging and five-minute RV, mean RV increased at p = 25% and decreased at p = 75% in all 12 depth and news combinations. With baseline news, moving from 0.5× to 6× depth shifted effects from +0.03759 to +0.00271 pp and from −0.02727 to −0.00267 pp, respectively. At 1× and p = 75%, doubling news intensity changed the effect from −0.01500 to −0.01600 pp. Halving it gave −0.01265 pp.
- The sampling interval can reverse the sign. At p = 75%, depth 1×, baseline news and three-minute hedging, mean differences for 1/3/5/15-minute RV were +0.00637 / −0.01339 / −0.01500 / −0.00508 pp.
- With baseline news, minute hedging and minute sampling, the H1 daily contrast between 0.5× and 2× was +0.06231 pp when all dealers were short and +0.00545 pp at 50/50. The H2 contrast from the penultimate to the final hour fell from +0.04268 to +0.00316 pp.
- At 50/50, dealers traded 2,193 shares per day in gross absolute volume, with 390 shares remaining after netting within auctions. Mean absolute price divergence from the fixed hedge was 0.00069%. Total trading volume rose by 1,120 shares per day on average. Mean daily dealer P&L across portfolios was about −0.01 model currency units.
- With exactly zero net exposure, synchronous three-minute hedging reproduced fixed-hedge prices despite gross daily turnover near 2,195 shares. Staggering the same dealers left about 607 shares per day after netting, with 0.00078% mean absolute price divergence. Five-minute RV rose by +0.00007 pp and no pair exceeded 0.01 pp. Staggered trading with a random 50/50 composition held constant gave −0.00014 pp. Redrawing signs daily gave about +0.00049 pp under both schedules.

## How to reproduce

Run the following commands in order from the project root with NumPy, SciPy and pandas installed.

~~~sh
python comparison/dealer-hedging/mixed-dealer-gamma/run.py
python comparison/dealer-hedging/mixed-dealer-gamma/timing.py
python comparison/dealer-hedging/mixed-dealer-gamma/summarize.py
~~~

- `PLAN.md` and `PLAN-timing.md` define the two studies. `market_mixed.py` extends `h3-frequency/market_frequency.py` with individual signs and offsets, gross flow and option positions by seed. `run.py` checks both single-sign cases and five schedules against the earlier engine, including balances and trade times.
- `positions.csv` contains signed portfolios. The 312,320 rows in `pairs.csv.gz` include fixed and exactly neutral controls. Keys are seed, p, depth, news, hedge and rv_step. `hedge=0` denotes the fixed hedge and `p=neutral` exact neutrality. Otherwise p is the probability of buying calls. We reuse the dealer draw across configurations. Weights range from 0.025 to 0.075, so buyer counts and exposure shares can differ.
- `primary.csv` contains the three main tests. `grid.csv` compares each schedule with the fixed hedge. `direct.csv` subtracts the schedule in `hedge` from three-minute hedging. `depth_hours.csv` reports paired H1/H2 contrasts and `net_sign.csv` splits 50/50 portfolios by realized net sign. The fields `lower` and `higher` use a tolerance of 1e−12 pp. The fields `lower_01` and `higher_01` count changes strictly beyond the practical threshold. The limits `ci_low` and `ci_high` are pointwise 95% t intervals for means. Holm correction covers the three main tests.
- `timing.csv.gz` and `timing_summary.csv` cover staggered hedging and daily reassignment. `timing.py` gives each dealer a fixed offset without changing trade frequency. `summarize.py` checks shared configurations against the main study.
- We average sampling offsets and the three measured days after warm-up within each seed. Volumes and P&L are daily means. Price divergence is the absolute percentage difference relative to the contemporaneous fixed-hedge price. These path metrics repeat across `rv_step` rows.

These results apply to the linear v5 auction, one option series, fixed absolute positions and the specified assignment of signs. Depth controls the slope of liquidity supply. The model omits order queues and treats dealer composition as an experimental input.
