# Six additional checks of baseline v5

**Replaying identical dealer orders at two depths reproduced nearly the entire mean H1 contrast at one-minute sampling. With long gamma, lower five-minute RV coincided with larger pricing errors relative to fundamental value.** A hypothetical auction using current-price delta under short gamma sometimes admitted three clearing prices. In baseline v5 dealer orders are known before clearing and the price is unique.

December 3, 2026. We hold v5 parameters fixed. The baseline uses the previous auction price for delta. The control holds the opening hedge throughout the session. Each comparison measures the effect of changing order flow, the dealer signal or the execution rule within the model.

## Six results

| Check | Results from paired simulations |
|---|---|
| [1. Replaying identical orders](01-replay/README.md) | Under short gamma, one-minute H1 was +0.06354 pp with ordinary hedging and +0.06399 pp when replaying the same orders from 1× at both depths. The interval for the mean difference lies within ±0.01 pp, although some pairs differ more. With five-minute RV, letting dealers respond to local prices raised mean H1 by 0.01385 pp. |
| [2. Three clearing prices](02-short-auction/README.md) | Applying current-price delta to short-gamma v5 states gave three prices in 2.312, 323 and 26 of 299.520 auctions at 0.5×, 1× and 2× respectively. At 1×, 115 of 256 three-day scenarios had such events, all in the final 22 minutes. The median price range was 33.1 bp. Switching to current-price delta raised the one-minute RV effect at 1× from +0.0256 to about +0.1813 pp. The two root-selection rules gave identical daily one-minute RV in 255 of 256 pairs. |
| [3. Pricing error relative to fundamental value](03-price-discovery/README.md) | Under long gamma at 1× with three-minute hedging, five-minute RV fell in all 256 pairs by 0.02684 pp on average. Absolute pricing error rose in 253 pairs, from 1.359 to 1.445 bp on average. After an isolated news shock the extra error at 15 minutes was only 0.0019–0.0026 bp across both directions. Daily errors alone cannot establish a persistent delay in responding to news. |
| [4. Variance from the paired control](04-volatility/README.md) | One-minute H2 rose from +0.04067 to +0.07985 pp. Under long gamma at 1×, the mean one-minute RV effect rose from +0.04636 to +0.14346 pp. The mean five-minute effect changed from −0.01851 to +0.01209 pp. Declines fell from 224/256 to 182/256 (pointwise 95% CI 65.1–76.6% for the latter). Large increases in a minority reversed the mean. |
| [5. Uncertainty about H3 across depths](05-depth-bands/README.md) | We pooled 512 independent scenarios from two archives at 40 depths. With long gamma, minute-by-minute hedging and one-minute RV, declines were in the minority at 0.5–2.5×, inconclusive at 3–4.25× and in the majority at 4.375–12×. At 4.375× the mean effect was only −0.00018 pp. With three-minute hedging and five-minute RV, all 512 pairs showed declines relative to a fixed hedge at every tested depth. At 12× the mean decline was only 0.00264 pp. |
| [6. Threshold versus scheduled hedging](06-threshold/README.md) | Mean trading frequency stayed within the 5% tolerance on new scenarios. For short and long gamma respectively, threshold hedging reduced mean absolute residual delta by 1.90 and 1.65 shares, raised daily turnover by 837 and 1.017 shares and increased five-minute RV by 0.00596 and 0.00877 pp relative to the timer. Under long gamma the upper interval bound reached 0.01050 pp. Against the fixed hedge, both rules lowered five-minute RV in most long-gamma pairs and raised it in all 256 short-gamma pairs. |

## Primary statistical tests

Each independent seed generates four sessions with common external shocks across rules. We discard the first and average the next three, weighting all five sampling offsets equally for five-minute RV. H2 compares how the effect of rebalancing relative to the fixed hedge changes across the last two 60-minute windows at 0.5× versus 2×. H3 concerns the share of declines, which can differ in direction from the mean change.

| Prespecified paired difference | Mean | Individual 95% CI | Holm-adjusted p across six tests |
|---|---:|---:|---:|
| One-minute H1, ordinary minus replay | −0.00045 pp | [−0.00292, +0.00201] | 0.717 |
| Daily price error, active minus fixed, long gamma and hedge 3 min | +0.08605 bp | [+0.08031, +0.09180] | 2.18 × 10⁻⁸³ |
| One-minute H2, control minus own variance input | +0.03918 pp | [+0.03003, +0.04834] | 7.83 × 10⁻¹⁵ |
| Mean one-minute RV effect under long gamma, same change | +0.09710 pp | [+0.07156, +0.12264] | 2.31 × 10⁻¹² |
| RV5, threshold minus timer, short gamma | +0.00596 pp | [+0.00488, +0.00705] | 5.02 × 10⁻²² |
| RV5, threshold minus timer, long gamma | +0.00877 pp | [+0.00704, +0.01050] | 1.73 × 10⁻¹⁹ |

The plan and its hash predate the runs. Each primary test compares the mean with zero using a two-sided paired t-test across 256 seeds. The [joint results](primary_family.csv) include standard errors, t statistics, raw p-values, medians, direction counts, changes beyond ±0.01 pp for RV and bootstrap intervals from 20,000 resamples of entire seeds. Lower and higher count negative and positive differences in each row. Check 2 reports frequencies and simultaneous intervals across depths. Check 5 uses bands over 80 points. Other comparisons are descriptive. All intervals are conditional on the specifications studied.

## Reproduction and verification

- [Plan](PLAN.md), [checksums](baseline.sha256) and [seed audit](seed_audit.json). Evaluation seeds run from 97,361,000 through 97,361,255. Check 6 selected thresholds by trading frequency on seeds 97,360,000–97,360,127 before evaluation. Neither range overlaps the 2,176 distinct seeds identified in 64 previous archives. Check 5 deliberately reuses earlier data.
- Each directory contains code, documentation, paired data or seed estimates, summaries and checks. Check 1 includes minute orders, check 2 records ambiguous states, check 3 gives paired errors by horizon and check 6 separates training and evaluation data. [Depth confidence bands](05-depth-bands/depth-bands.png).
- The [cross-check](cross_check.json) reconstructs 1,536 primary differences, the joint decisions and all 63 intersection hypotheses equivalent to Holm correction. Across 12,288 baseline RV values matched by seed, the largest discrepancy between implementations was 4.54 × 10⁻¹² pp. An independent scalar solver recovered all 3,754 ambiguous observations across the three paths in check 2.
- Use Python 3.12 and the [v5 dependencies](../../../v5/requirements.txt). Check 2 requires a C++17 compiler. Follow the individual README instructions for checks 1 and 3, then 2, then 4, 5 and 6. Finally run the following commands from the repository root.

~~~sh
v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/check_seeds.py
v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/combine.py
v5/.venv/bin/python comparison/hypothesis-checks/six-defense-checks/verify_all.py
~~~

The seed audit uses the 64 archives in the original `seed_audit.json`. A later schedule experiment deliberately reuses these scenarios. The verifier `verify_all.py` accepts the original checksums, the translated release snapshots and the complete set published on `main` in commit `0ddc8d2`. The latter updates only Codex attribution headers in `v5/market.py` and `v5/settings.py`.

The findings apply to the specified dealer rules and common news process. Applying them to SPY would require evidence on positions, trading decisions and available liquidity.
