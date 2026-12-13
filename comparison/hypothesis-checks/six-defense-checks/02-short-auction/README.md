# Current delta with negative gamma

At the initial states v5, clearing from the current delta sometimes allows **Three different prices for the same news and the same requests from other agents**. The smaller the market, the more often it happened. At a depth of 1×, ambiguity was encountered at least once in 115 of the 256 scenarios. Each of these scenarios contains three measurable sessions.

| Depth | Auctions with three prices out of 299,520 | Share of minutes, % [joint bootstrap 95%] | scenarios with at least one episode | A minute to expiry in these episodes | Median/maximum price spread, log-b.p. |
|---|---:|---:|---:|---:|---:|
| 0,5× | 2 312 | 0,772 [0,651; 0,893] | 216/256 | 1–66 | 66,03 / 68,29 |
| 1× | 323 | 0,108 [0,081; 0,135] | 115/256 | 1–22 | 33,09 / 34,14 |
| 2× | 26 | 0,0087 [0,0037; 0,0137] | 19/256 | 1–5 | 15,64 / 17,02 |

The price range is 10,000 × ln (upper price/lower price); the median refers to minutes with multiple roots. On the 1× form of the equation, nonmonotony was allowed in 6,814 states, three actual roots were found in the equation 323. At three depths, most minutes yield a single root. There were no references to the basic data.

## How Many Prices Appear

For a short call, a dealer on a rise in price buys shares. If near the strike before closing the volume of the desired hedge increases faster than the counter supply, the total demand can cross the supply three times. The equation and symbols are given in [plan](PLAN.md). Delta is limited to zero and one, so in a linear sentence with a positive slope, there is always at least one root. Analytical reversal points divide the function into intervals, at each root is searched for by bisection. In positive outward inclinations, a simple iteration of price has a derivative less than one modulus. This is a local property of a given update mechanism. The convergence of the numerical search of the root in the segment is checked separately.

## What happens on the full trajectory

For each state from the table, the history before the auction is taken from **lag v5**. Two more full-fledged branches start using the current delta from the first minute of warming up and then form their own prices, volatility estimates and portfolios. The rule “previous mark” chooses the closest to the past price of all the allowable. The “no new bid” rule selects the closest to the clearing price of other participants from locally stable external roots. Among the 323 multi-valued states of lag v5 at 1×, the rule would choose different prices in the 47. Already on the full trajectory of the nearest previous mark at 1× there are 87 multi-valued states, with an alternative choice of 86.

| Branch at 1× | Daily RV supplementation₁ against fixed, pp | Addition of RV₅ against fixed, pp |
|---|---:|---:|
| Delta at past price, v5 | +0,02557 | +0,04334 |
| Current delta, closest previous mark | +0,18131 | +0,04474 |
| Current delta, stable root at price without new bid | +0,18127 | +0,04475 |

The current rules have a minute RV 1× higher than the fixed one of 256/256 pairs. Direct pair difference of two current rules (last line minus penultimate)) −0.000040 pp for RV₁, descriptive 95%-T-interval [−0,000118; +0,000039]. In 255 scenarios RV₁ In one case, it decreased by more than one 0.01 pp; the fork of this path originated in the warm-up session. Nana 0.5× Both current branches give different RVs in 3 of 256 scenarios, 2× They're all the same. So these two specific rules yielded similar results on average. Arbitrary rules for resolving ambiguity were not separately evaluated.

**H1 and H2.** For a minute RV on these seed H1 was +0.06354 pp in v5 and about +0.4605 at the current delta with either of the two rules. H2 rose from +0.04067 to about +0.2316 pp These are descriptive estimates in the full transition to the calculation of delta at the auction price. The growth includes the dealer's reaction in single-price auctions.

## Statistical procedure and limits of conclusions

Independent 256 scenarios. The same seed sets the external shocks of all branches and depths. The frequency table uses 20,000 bootstrap samples of entire three-day seed profiles and a maximum of standardized deviations at three depths. The intervals are approximate and take into account the dependence of minutes and depths. For the purpose of conservative verification in [full-sheet](frequency.csv) There are bounds with guaranteed co-coverage within each rule: three Heffding intervals for limited mean fractions and three Klopper–Pearson intervals for scenarios with at least one event divide the error rate of 5%. If q is the probability of at least one event in three days, then q/1170 ≤ the average fraction of minutes ≤ q. On 1× conservative boundaries for the probability of at least one event are 36.69–53.35%, for the average fraction of minutes – 0.031–10.454%. The wide last boundary shows the warranty price without assumptions about the frequency and duration of intraday episodes in new scenarios.

For RV₅ Five phases and three days are averaged in each seed, taking into account short edge blocks. For paired contrasts, individual t-intervals by seed are given, separately the number of positive and negative differences, draws and changes greater than 0.01 pp. Slices of rare changes are sensitive to individual scenarios. The conclusion describes a predetermined minute auction.

## Reproduction and data

From this directory in Python environment v5, with C++17 compiler:

```sh
python -m unittest -v test_roots.py
python run.py
python summarize.py
python verify.py
```

- [Root calculation](roots.cpp), [wrapping and selection rules](equilibrium.py), [experience-driven](run.py). The engine imports v5. In the local copy of the function in memory, a call is inserted immediately before clearing. Standard shocks, requests from other agents, balances and interday calculations are executed by the code v5.
- [Statistics by seed](root_pairs.csv.gz) and [all-meaning observations of three branches](ambiguous.csv.gz). In the journal numbers of measured days 1-3 and minutes 1-390, prices are logarithmic relative to the previous mark, root indices from zero. Three windows of the summary — all measured minutes, the last hour, separately warming up.
- [Paired RVs](rv_pairs.csv.gz), [branch-matching](rv_contrasts.csv), [H1 and H2](h1_h2_descriptive.csv), [cross-checking](verify.py) and [enforcement](audit.json). At three seed of each depth, the full-time yields, prices, volumes and hedges matched in bit terms. In all branches on all seed, the information and client flows coincided at the appropriate scale. On 205 states, an additional scalar test was carried out with a search on a dense grid. For everyone 3 754 records of several decisions they are independently restored by the Brent method; the maximum difference with the archive is less 6×10⁻¹⁶ Log price.
