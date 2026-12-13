# One expiry and several strikes

Spreading 650 units across five strikes reduces one-minute H2 by about 93%, from +0.03793 to +0.00269 pp of hourly RV. The paired difference across 256 independent scenarios is −0.03524 pp (individual 95% CI −0.04150 to −0.02898, unadjusted two-sided p = 1.46 × 10⁻²³). H2 stays positive but falls below 0.01 pp. H2 compares the change in the hedging effect from the penultimate to the final hour at 0.5× versus 2× depth.

| Call portfolio | Units | Opening gamma relative to one strike at 650 units | One-minute H1 (pp) | One-minute H2 (pp) | H3 declines out of 256 at 1/3/5/15 min |
|---|---:|---:|---:|---:|---|
| One strike at the opening price | 650 | 1.000 | +0.06288 | +0.03793 | 2 / 234 / 235 / 220 |
| Three, −0.5 to +0.5 daily standard deviations | 650 | 0.922 | +0.03007 | +0.00709 | 6 / 256 / 256 / 256 |
| Five, −1 to +1 daily standard deviations | 650 | 0.796 | +0.01695 | +0.00269 | 12 / 256 / 256 / 256 |
| Five strikes, matched opening gamma | 817 on average | 1.000 | +0.02973 | +0.00396 | 3 / 256 / 256 / 256 |

At 0.5× depth the one-strike hedge raised one-minute RV by +0.02932 pp in the preceding hour and +0.06901 pp in the last. For five strikes the increases were +0.00966 and +0.01249 pp. Matching opening gamma still leaves H2 0.03397 pp below baseline (95% CI for the difference −0.04017 to −0.02777). Opening delta, portfolio value and subsequent intraday gamma were free to vary.

After Holm correction across 12 tests per portfolio, H1 and H2 hold at all four RV intervals in all four portfolios. H3 holds at three, five and 15 minutes. With five strikes at 15-minute sampling, only 42 of 256 pairs show a decline exceeding 0.01 pp. All dealers hold the same sign and update synchronously every minute at the previous price. Position size and strike dispersion are model inputs.

## How the comparison works

Each day, strikes are set relative to opening spot using daily volatility forecast from the opening EWMA. All calls share an expiry and retain their strikes throughout the day. The weighted sum of call deltas determines stock demand. We use common shocks across portfolios for each of 256 independent seeds, discard the first day and average the next three days and all RV offsets within each seed. The fixed hedge opens outside the auction and never trades intraday, so all portfolios share the same control price path at each depth. On four seeds the one-strike model matches individual v5 agents across all three sign-depth combinations and both hedge rules to within 2.98 × 10⁻¹⁴ in one-minute log returns.

From the repository root in the v5 environment run `python comparison/hypothesis-checks/four-market-checks/02-strikes/run_strikes.py`.

- [Plan before calculation](PLAN.md), [code](run_strikes.py) and [v5 reconciliation](audit.json).
- [Paired RV by seed and window, in percent](pairs.csv.gz), [opening exposure and gamma averaged over three days of rebalancing](opening_books.csv.gz).
- [H1–H3 estimates and intervals](summary.csv), [paired differences and corrections](direct.csv). For H3, `estimate` and `change` give the proportion of declines and its change. The field `mean_pp` gives the mean RV difference or its change. The primary five-strike comparison belongs to the joint experiment family. A separate correction covers 35 secondary paired comparisons.
