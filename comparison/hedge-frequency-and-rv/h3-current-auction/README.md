# H3 and the price at which the dealer calculates delta

With a positive gamma, a depth of 1× and a minute-by-minute hedge, the price selection changed the H3 output on the minute RV. The state rule v5 yielded a reduction of 5 out of 256 scenarios in the relatively fixed hedge. When dealers filed bids based on the current auction price, a decline occurred in all bids 256. On a five-minute RV, most of the declines were observed under both rules.

| Step RV | Comparison (first mode minus second) | Below/higher | Lower/higher than 0.01 pp | Average difference, pp [individual 95% CI] |
|---|---|---:|---:|---:|
| 1 minute | Past price − fixed-weight | 5 / 251 | 0 / 219 | +0,04480 [+0,03894; +0,05090] |
| 1 minute | Current price − fixed-weight | 256 / 0 | 256 / 0 | −0,10704 [−0,11016; −0,10392] |
| 1 minute | Current − past price | 256 / 0 | 256 / 0 | −0,15184 [−0,15956; −0,14432] |
| 5 minutes | Past price − fixed-weight | 235 / 21 | 216 / 15 | −0,02010 [−0,02203; −0,01807] |
| 5 minutes | Current price − fixed-weight | 256 / 0 | 255 / 0 | −0,03208 [−0,03319; −0,03098] |
| 5 minutes | Current − past price | 224 / 32 | 82 / 0 | −0,01198 [−0,01424; −0,00984] |

Each scenario gives one observation, an average of three sessions after warming up. For a five-minute RV, five phases of observation are first averaged. When counting from the opening alone, we get 231 and 256 reductions relative to the fixed hedge, and when comparing directly, 193 out of 256 in favor of the current price. There was no one in those comparisons. After the Holm correction on the six main tests, only the original minute rule v5 failed to pass the criterion of most reductions (p = 1). The maximum corrected p is less than the other five tests 2.4 × 10⁻³⁶.

## Interpreting

In the standard v5, the volume of the dealer’s application is already known by the beginning of the auction. In the alternative rule, the amount depends on the execution price. As the share price rises, the delta long position in the call increases. He's already offering more shares at this auction. When the stock price falls, it increases counter demand. The parameters of the news, the schedule of transactions, the rule of variance assessment and calculations for repayment are general. Changing the price rule is enough to reverse the output of the minute H3 in this configuration. The experiment determines the model sensitivity at a given depth and gamma sign. To choose a rule that better describes real dealers, you need independent data on orders and execution.

## Data and reproduction

- [Plan](PLAN.md) fixed before the main run. In [pairs.csv](pairs.csv) RVs are mapped for 256 seed, two steps, and two counting methods. RV values as a percentage per session.
- [summary.csv](summary.csv) It contains all the comparisons and exact numbers of decreases. The intervals for the share are exact binomial, for the average difference are percentile for 20,000 bootstrap samples of whole seed.
- [run.py](run.py) Use v5 for past price and fixed control. For the new branch, only the calculation of the dealer's request and the clearing call are replaced in memory. [auction_rule.py](auction_rule.py) Finds a single root by the method of bisection. [summarize.py](summarize.py) It builds a table of saved pairs.
- [audit.json](audit.json) It contains a reconciliation of general shocks and maximum errors in 399,360 auctions, including warming up. The discrepancy between the found and the actual change in the log price is less 2.1 × 10⁻¹⁷. On the three seed, the results are further verified with a separate calculation of aggregate demand and the Brent scalar solver. The maximum difference in all three modes, two steps and both frames is less 6 × 10⁻¹⁵ pp

From the root of the project in the environment with dependencies v5

```sh
python comparison/hedge-frequency-and-rv/h3-current-auction/run.py
python comparison/hedge-frequency-and-rv/h3-current-auction/summarize.py
```
