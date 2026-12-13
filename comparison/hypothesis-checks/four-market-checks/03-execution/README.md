# Spreads, price limits and hedge execution

With positive gamma at depth 1×, the previous-price hedge raised daily one-minute RV by 0.04178 pp without restrictions and lowered it by 0.00916 pp with a spread and price limit. Under the current-price rule, RV fell in every pair in both cases.

| Execution rule | Fill rate, previous/current price | Previous price, mean RV change (pp) and declines out of 256 | Current price, same measures |
|---|---:|---:|---:|
| No restrictions | 100% / 100% | +0.04178, 2 | −0.10326, 256 |
| Just the spread | 100% / 100% | +0.04178, 2 | −0.10326, 256 |
| Only the price limit | 85.9% / 99.8% | −0.00491, 185 | −0.10348, 256 |
| Price limit and spread | 82.4% / 99.8% | −0.00916, 218 | −0.10351, 256 |

The current-minus-previous gap narrowed from −0.14504 to −0.09435 pp. The primary paired change was +0.05069 pp (individual 95% CI +0.04569 to +0.05570). With both restrictions, both rules yielded a significant majority of one-minute declines after Holm correction over 64 additional tests. Under the previous-price rule, 133 of 256 pairs showed declines exceeding 0.01 pp even though the absolute mean effect was smaller.

**Short gamma.** One-minute H1 fell from +0.06288 to −0.01972 pp (95% CI −0.02324 to −0.01620). RV changed by −0.02324 pp at 0.5× and −0.00352 pp at 2×. H1 stayed significantly positive at three, five and 15 minutes. One-minute H2 fell from +0.03793 to +0.00988 pp. Three-minute H2 remained positive but inconclusive after correction (p = 0.083). H2 retained support at one, five and 15 minutes.

**Execution.** Dealers buy at the ask and sell at the bid around the auction mark. The buy ceiling and sell floor lie one baseline minute standard deviation (about 5.25 bp) above and below the previous mark. The full spread is 0.30 standard deviations (about 1.58 bp). Orders may fill partially at the limit and remain unfilled beyond it. Subsequent orders use actual holdings. The fill rate divides total executed volume by total requested volume, including renewed requests for outstanding amounts.

The spread changes transaction prices and costs. Without a limit, cost-insensitive dealers execute the entire target quantity, so mark-based RV is identical in the first two rows. Under current-price delta, order size depends on the clearing price, which can change fill rates. These results apply to the specified spread and limit. We do not model order queues or individual trade prices.

[Plan and equations](PLAN.md), [code](execution_study.py), [primary contrast](primary.csv), [64 tests](hypotheses.csv), [execution summary](fills_summary.csv), [paired observations](pairs.csv.gz), [fills by seed](fills.csv.gz), [path checks](verification.csv). Run `python comparison/hypothesis-checks/four-market-checks/03-execution/execution_study.py` from the repository root in the v5 environment.
