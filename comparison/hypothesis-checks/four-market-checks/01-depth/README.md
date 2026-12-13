# Liquidity withdrawal after large price moves

With short gamma at nominal depth 1×, minute-by-minute hedging raised daily one-minute RV by **0.0242 pp** at constant depth. Halving depth for five minutes at random times raised the effect to **0.0322 pp**. The same duration of reduced liquidity after large price moves raised it to **0.0420 pp**. Both the loss of liquidity and its timing matter.

| Depth rule | Minutes at half depth | Hedging effect on RV (pp) | Mean absolute price gap (% of control price) |
|---|---:|---:|---:|
| Constant | 0% | +0.02421 | 0.00550% |
| Random timing | 14.50% | +0.03218 | 0.00661% |
| Reference-price trigger | 14.50% | +0.04199 | 0.00703% |
| Own-price trigger | 14.69% control / 15.33% hedge | +0.05036 | 0.00747% |

## Separating timing from duration

We use 256 independent seeds and fixed v5 parameters. Dealers calculate delta at the previous price. Each seed supplies four sessions of common news and client orders. We discard the first session. Halving the slopes of all liquidity providers’ demand schedules doubles the log-price impact of a given order during an episode.

A reference market with constant depth 1×, a fixed hedge and the same shocks determines episode timing independently of rebalancing. A move exceeding two input standard deviations in absolute value triggers five auctions at half depth from the next minute. Episodes stay within half-hour blocks with at least one normal minute between episodes. Randomizing start times preserves each half-hour’s episode count and duration. We average four placements within each seed.

In an additional run each market responds to its own previous return. The effect then includes any change in episode counts caused by hedging. The model specifies liquidity withdrawal directly. It does not identify motives, queue positions, cancellations or spoofing.

## Statistical evidence

The primary family includes four two-sided paired contrasts at short gamma, depth 1× and minute-by-minute hedging. All four remain significant after Holm correction. The individual 95% t intervals use independent seeds. Resampling entire seeds gives similar bounds. The price gap is a percentage of the control price, so differences in that gap are in percentage points.

| Indicator | After movement minus constant depth | After movement minus random time |
|---|---:|---:|
| Change in daily RV, pp | +0.01778 [0.01594, 0.01963] | +0.00981 [0.00848, 0.01114] |
| Absolute price gap, pp | +0.00153 [0.00142, 0.00164] | +0.000423 [0.000386, 0.000459] |

Compared with randomly timed episodes, episodes after large moves raise the RV effect in 240 of 256 pairs and the absolute price gap in 255. The mean timing effect on RV is slightly below the 0.01 pp reference threshold and its interval crosses that threshold. Compared with constant depth, the entire interval exceeds 0.01 pp.

## Basic hypotheses

| Regime | One-minute H1 (pp) | One-minute H2 (pp) | H3 declines out of 256 at 1/3/5/15 min |
|---|---:|---:|---:|
| Constant | +0.06288 | +0.03793 | 2 / 234 / 235 / 220 |
| Random episodes | +0.08870 | +0.05311 | 0 / 227 / 239 / 215 |
| Reference-price trigger | +0.11304 | +0.06273 | 1 / 218 / 235 / 219 |
| Own-price trigger | +0.18754 | +0.11719 | 1 / 170 / 197 / 195 |

Holm correction covers 12 secondary tests per regime. All decisions match constant depth. H1 and H2 hold at every sampling interval. H3 at positive gamma and depth 1× holds at three, five and 15 minutes. One-minute declines are rare. Differences between regimes in the table are descriptive.

## Reproduction

From the repository root in the v5 environment run `python comparison/hypothesis-checks/four-market-checks/01-depth/run.py`. [Plan before launch](PLAN.md), [code](run.py), [four primary contrasts](primary.csv), [Statistics H1-H3](hypotheses.csv), [Levels by market configuration](levels.csv), [numerical reconciliation with full v5](audit.json).

The [paired data](pairs.npz) store `rv` by regime, gamma sign and depth, RV interval, window, hedge rule and seed. The displacement array averages 100 × abs(S_active / S_fixed − 1) over observed minutes. Prices evolve continuously from the start of the warm-up. The array `thin_pct` gives the fraction of minutes at reduced depth in each market. The array `reference_calendar` stores all four days of episodes. The archive includes axis labels and seeds.
