# Six additional checks of the base v5

**The depth almost completely explained the average minute contrast of H1, even when the same applications were played. The decrease in the five-minute RV at the long gamma was accompanied by a larger error in price relative to fundamental value.** An alternative auction with the current delta and short gamma revealed states with three allowable prices. In a regular v5, the application is known in advance and clearing is unambiguous.

December 3, 2026. All results are obtained inside the model with frozen parameters v5. The base paths use the previous price for the hedge. The control maintains the initial hedge throughout the session. Comparisons with the replacement of the application tape, signal, or execution method measure the contribution of a particular intervention in that simulator.

## Six results

| Verification | What the pair runs showed |
|---|---|
| [1. Reproduction of applications](01-replay/README.md) | For short gamma, the usual H1 per minute RV was +0.06354 pp. Reproduction in the small and deep market of one tape from the market 1× gave +0.06399. The average difference interval lies within ±0.01 pp; in some pairs the differences are more noticeable. When measuring RV times 5 minutes, the dealer's usual adaptation added to the H1 average 0.01385 pp |
| [2. Three prices of one auction](02-short-auction/README.md) | In the lag states v5 tested a hypothetical calculation at the current price at short gamma. Nana 0.5×, 1× and 2× found three prices in 2312, 323 and 26 of 299 520 auctions, respectively. Nana 1× events met 115 of 256 three-day scenarios, only in the last 22 minutes. The median price range in such an event is 33.1 b.p. In the actual transition to the current delta, the 1× minute gain of RV increased from +0.0256 to about +0.1813 pp. Two given root selection rules yielded the same daily minute RV of 255 out of 256 pairs. |
| [3. Error of price relative to fundamental value](03-price-discovery/README.md) | Positive gamma, 1×, hedge every three minutes. The five-minute RV decreased in all 256 pairs at 0.02684 pp on average. The absolute error to the known fundamental value model increased from 1.359 to 1.445 bp, an increase of 253 pairs. After the isolated news at the same settings, the additional error after 15 minutes was only 0.0019-0.0026 bp for the two shock directions. A daily result alone does not establish a permanent delay in reaction to news. |
| [4. Dealer uses variance estimation from pair control](04-volatility/README.md) | Minute H2 increased from +0.04067 to +0.07985 pp With a long gamma and 1× Average RV per minute increase has increased with +0.04636 before +0.14346 pp On a five-minute RV, the average effect changed the sign with −0.01851 before +0.01209 pp; the share of decreases has decreased with 224/256 before 182/256 and kept the majority (point) 95% Dee 65.1–76.6% for the second value). Growth in scenarios is large enough to turn the average. |
| [5. How well the H3 boundary is determined](05-depth-bands/README.md) | Two previous archives, 512 independent scenarios and 40 depths. With a long gamma for a hedge of 1 min / RV 1 min, a decrease in the minority at nodes of 0.5–2.5 ×, in most by 4.375–12 ×, the uncertainty zone is 3–4.25 ×. At the knot 4.375× everything −0.00018 pp on average. For hedge 3 min/RV 5 min at each of the 40 depths, the decrease is at all 512; at 12 × the average decrease is only 0.00264 pp. The findings relate to the comparison of a fixed hedge on a verified grid. |
| [6. Overhearing at a threshold instead of a timer](06-threshold/README.md) | The average frequency of trading fell into the tolerance of 5% on new scenarios. With short/long gamma, the threshold reduced the average absolute residual delta by 1.90/1.65 shares and increased daily turnover by 837/1017 shares. The five-minute RV market averaged higher than the timer at 0.00596/0.00877 pp. For a long gamma, the upper limit of the interval reaches 0.01050 pp. Both rules still yield less RV than a fixed hedge in most pairs with long gamma; with short, RV5 grew in all 256 pairs for both rules. |

## Main statistical audits

One independent scenario sets 4 market days. The first day serves as a warm-up. One seed is the average of the next 3-day assessments. In scenarios, all branches have the same external shocks. For RV5 in each daily estimate, the same weight for the five shifts. For H2, two hours of 60 minutes are used, the hedge effect is the active minus fixed. The difference between the depths of 0.5× and 2× was estimated. Most H3s and the average difference sign RV answer different questions.

| Predetermined pair difference | Average | Individual 95% CI | Holm-adjusted p on 6 Tests |
|---|---:|---:|---:|
| Minute H1, normal minus played tape | −0.00045 pp | [−0,00292; +0,00201] | 0,717 |
| Daily price error, active minus fixed, long gamma and hedge 3 min | +0.08605 bp | [+0,08031; +0,09180] | 2,18 × 10⁻⁸³ |
| Minute H2, variance from control minus own | +0.03918 pp | [+0,03003; +0,04834] | 7,83 × 10⁻¹⁵ |
| Minute average gain of RV for long gamma, same replacement | +0.09710 pp | [+0,07156; +0,12264] | 2,31 × 10⁻¹² |
| RV5, threshold minus timer, short gamma | +0.00596 pp | [+0,00488; +0,00705] | 5,02 × 10⁻²² |
| RV5, threshold minus timer, long gamma | +0.00877 pp | [+0,00704; +0,01050] | 1,73 × 10⁻¹⁹ |

The plan and hash are recorded before the checks are launched. In all six primary tests, the zero average is checked by a two-sided t-test at 256 seed. In [common-table](primary_family.csv) There are standard errors, t, unadjusted p, medians, change-of-direction frequencies and exceedances of ±0.01 pp for RV, as well as bootstrap intervals for 20,000 repeat samples of whole seed. Lower/higher columns count the value sign in the corresponding row. For example, in the first line it is the usual H1 minus H1 on the tape. For No2 Frequencies and combined depth intervals are given, for No5 — band-to-wheel 80 Dots. The rest are descriptive. Bands and intervals estimate uncertainty within selected specifications.

## Reproduction and verification

- [Preliminary plan](PLAN.md), [check-sum](baseline.sha256) and [freshness-check](seed_audit.json). 97,361,000–97,361 new simulations were used 255. Thresholds in No. 6 were selected separately according to the frequency of transactions at 97,360,000–97,360,127 prior to the launch of the valuation. In 64 Previous archives with clear identifiers found 2176 There are no different seed, no intersections with the two new ranges5 It uses old data intentionally.
- Each of the six directories contains code, README, individual outcomes or seed values, summaries and checks. In No. 1, the minute-by-minute flow is also saved, in No. 2 the coordinates of all the ambiguities found, in No. 3 the paired errors on the horizons, in No. 6 the training and verification panels are separated. [Graphic of confidence bands by depth](05-depth-bands/depth-bands.png).
- According to the data saved separately restored 1536 Primary Differences, Common Solutions and All 63 Hypothetical intersections equivalent to the Holm Amendment. Cross-checked 12 288 initial RV values from different implementations on one seed; the greatest divergence 4.54 × 10⁻¹² pp Inspection No2 The independent scalar solver has restored everything 3754 multi-valued observations on three types of trajectories. [Cross-checking summary](cross_check.json).
- Source Environment: Python 3.12 s [dependencies v5](../../../v5/requirements.txt)2 requires a C++17 compiler. From the root of the project, teams from README each experience run in order of 1 and 3 → 2 → 4, 5, 6. Then execute the commands below.

~~~sh
.venv/bin/python comparison/hypothesis-checks/six-defense-checks/check_seeds.py
.venv/bin/python comparison/hypothesis-checks/six-defense-checks/combine.py
.venv/bin/python comparison/hypothesis-checks/six-defense-checks/verify_all.py
~~~

When repeating the seed freshness check, 64 archives listed in the original file are used `seed_audit.json`. A later experiment with schedules deliberately repeats the same scenarios. To verify the source code `verify_all.py` receives two complete sets of checksums: fixed before calculation and published in `main` commuter `0ddc8d2`. In the second set, only the Codex attribution lines in the headers differ `v5/market.py` and `v5/settings.py`.

The results describe the model market with a common news feed and a given dealer rule. Transfer to SPY would require separate observations of positions, trading decisions and available liquidity.
