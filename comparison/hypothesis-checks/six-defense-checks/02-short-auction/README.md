# Multiple clearing prices with short gamma and current-price delta

At some baseline v5 states, using the current price for delta admits **three clearing prices for identical news and nondealer orders**. Ambiguity was more frequent at lower depths. At 1× it occurred in 115 of 256 scenarios over three measured sessions each.

| Depth | Three prices out of 299.520 auctions | Share of minutes, % [simultaneous 95% bootstrap CI] | Scenarios with an episode | Minutes to expiry | Median/maximum range (log bp) |
|---|---:|---:|---:|---:|---:|
| 0.5× | 2 312 | 0.772 [0.651, 0.893] | 216/256 | 1–66 | 66.03 / 68.29 |
| 1× | 323 | 0.108 [0.081, 0.135] | 115/256 | 1–22 | 33.09 / 34.14 |
| 2× | 26 | 0.0087 [0.0037, 0.0137] | 19/256 | 1–5 | 15.64 / 17.02 |

The range is 10,000 × ln(upper price / lower price) for auctions with multiple solutions. At 1× the equation allowed nonmonotonicity in 6,814 states and actually had three roots in 323. Most minutes had one root at all three depths. There were no tangencies in the main data.

## Why three solutions can arise

Short-call dealers buy shares as prices rise. Near expiry and close to the strike, hedge demand can grow faster than opposing supply, allowing three intersections. See the [equation and notation](PLAN.md). Delta is bounded between zero and one, so a positively sloped linear supply guarantees at least one root. Analytic turning points divide the equation into monotone intervals for bisection. At locally stable outer roots, the absolute derivative of simple price iteration is below one. This local property differs from numerical convergence of the bracketed root search.

## Full price paths

The table uses histories from baseline v5 with lagged delta. Two additional simulations use current-price delta from the first warm-up minute and evolve their own prices, volatility estimates and portfolios. The first chooses the solution nearest the previous price. The second chooses the locally stable outer solution nearest the price without a new dealer order. The rules would disagree in 47 of the 323 ambiguous baseline states at 1×. On their own paths they encounter 87 and 86 ambiguous states respectively.

| Rule at 1× | Change in daily one-minute RV vs fixed (pp) | Change in daily five-minute RV vs fixed (pp) |
|---|---:|---:|
| Previous-price delta, v5 | +0.02557 | +0.04334 |
| Current-price delta, nearest previous mark | +0.18131 | +0.04474 |
| Current-price delta, stable root nearest price without a new dealer order | +0.18127 | +0.04475 |

At 1× both current-price rules raised one-minute RV relative to the fixed hedge in all 256 pairs. The second rule minus the first averaged −0.000040 pp (descriptive 95% t interval −0.000118 to +0.000039). One-minute RV was identical in 255 scenarios. In one it fell by more than 0.01 pp after paths diverged during warm-up. At 0.5× the rules differed in 3 of 256 scenarios and at 2× they agreed in all. Other selection rules remain untested.

**H1 and H2.** At one-minute sampling, H1 rose from +0.06354 pp in v5 to about +0.4605 pp under either current-price rule. H2 rose from +0.04067 to about +0.2316 pp. These descriptive changes include dealer responses in auctions with a unique price.

## Statistical procedure and limits of conclusions

Each of 256 independent seeds supplies common external shocks across depths and rules. We resample entire three-day profiles 20,000 times and take the maximum standardized deviation across depths. The approximate simultaneous intervals allow dependence across minutes and depths. For a conservative check, the [frequency table](frequency.csv) splits the 5% error budget within each rule across three Hoeffding intervals for mean fractions and three Clopper–Pearson intervals for the probability q of at least one episode in three days. The mean fraction of minutes lies between q/1,170 and q. At 1× conservative bounds are 36.69–53.35% for at least one episode and 0.031–10.454% for the mean fraction of minutes. The latter is wide because we make no assumptions about episode frequency or duration in new scenarios.

Five-minute RV averages five offsets and three days within seed, retaining short boundary blocks. Paired contrasts include individual t intervals, counts of both signs and ties, and counts of changes beyond 0.01 pp. Rare events are sensitive to individual paths. Findings apply to this minute auction.

## Reproduction and data

Run in this directory with the v5 environment active and a C++17 compiler available.

```sh
python -m unittest -v test_roots.py
python run.py
python summarize.py
python verify.py
```

- [Root solver](roots.cpp), [selection rules](equilibrium.py), [simulation](run.py). The engine inserts a call immediately before clearing in an in-memory copy of the v5 function. Original v5 code handles shocks, other agents’ orders, balances and overnight transitions.
- [Statistics by seed](root_pairs.csv.gz) and [ambiguous auctions across three paths](ambiguous.csv.gz). Measured days run from 1 to 3 and minutes from 1 to 390. Prices are log changes from the previous mark. Roots use zero-based indices. Summaries cover all measured minutes, the last hour and warm-up separately.
- [Paired RV](rv_pairs.csv.gz), [rule contrasts](rv_contrasts.csv), [H1 and H2](h1_h2_descriptive.csv), [cross-check](verify.py) and [audit](audit.json). Baseline returns, prices, volume and hedges matched bit for bit on three seeds at each depth. News and client flows matched across all seeds and rules at the appropriate scale. A dense scalar grid checked 205 states. Brent’s method independently reconstructed all 3,754 ambiguous records within 6 × 10⁻¹⁶ in log price.
