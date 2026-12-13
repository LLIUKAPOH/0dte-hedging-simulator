# Spread, bid price limit and executed hedge

With a positive gamma and a depth of 1×, the bid price restriction changed the sign of the average effect of the minute-by-minute hedge at the previous price. Without limits, minute RV rose by an average of 0.04178 pp; at the spread limit it decreased by 0.00916 pp At the current price, the RV declined in all pairs in both modes.

| Enforcement | Volume completed, past/current delta | Minute RV at past price, average and number of decreases out of 256 | At the current price |
|---|---:|---:|---:|
| No restrictions | 100% / 100% | +0,04178; 2 | −0,10326; 256 |
| Just the spread | 100% / 100% | +0,04178; 2 | −0,10326; 256 |
| Only the price limit | 85.9% / 99.8% | −0,00491; 185 | −0,10348; 256 |
| Price limit and spread | 82.4% / 99.8% | −0,00916; 218 | −0,10351; 256 |

The “current minus past” gap narrows with −0.14504 before −0.09435 pp Its pair change is +0.05069 pp, individual 95% CI from +0.04569 to +0.05570. That's the main contrast. Within the family of 64 additional tests, most of the decreases in the minute step at the spread limit pass the Holm correction for both rules. At the previous price, 133 of the 256 declines are greater than 0.01 pp, although the average effect on the module is less than this threshold.

**Other hypothesis.** With a negative gamma, the minute H1 changed sign from +0.06288 to −0.01972 pp (95% CI for the last estimate from −0.02324 to −0.01620). Addition of RV to 0.5× makeup −0.02324 pp, on 2× — −0.00352. At steps 3/5/15 minutes, H1 remains positive and confirmed. Minute H2 weakens from +0.03793 to +0.00988 pp At step RV 3 minutes H2 is positive, but after correction for the entire additional family p = 0.083. At 1/5/15 minutes, support is maintained.

**What's been verified.** The dealer buys by ask or sells by bid around the auction mark. For each minute, it sets the maximum purchase price or minimum sale price relative to the previous mark. Limit ±1 initial minute sigma (about 5.25 bp); total spread is 0.30 sigma (about 1.58 bp). When touching the limit, partial execution is possible, with an unattainable price - zero. The following application takes into account the actual position. Share of the volume in the table - the ratio of the total executed to the total required for all minute applications. The repeated desire to finish the remainder enters the denominator of the next minute.

The spread itself changes the execution price and the dealer’s costs. In scenarios, without limiting the price, the dealer is insensitive to costs, so sends and executes the entire target volume. Equality of RV in terms of market marks in the first two lines follows from the device model. The current delta means a conditional application. The frequency of filling the limits depends on its differences from the application of a fixed to the auction size. The check characterizes the specified width of the spread and limit. The queue of applications and prices of individual prints are not modeled here.

[Plan and equations](PLAN.md), [code](execution_study.py), [primary](primary.csv), [64 inspections](hypotheses.csv), [execution](fills_summary.csv), [paired](pairs.csv.gz), [seeding](fills.csv.gz), [trajectories](verification.csv). From the root of the project: `.venv/bin/python comparison/hypothesis-checks/four-market-checks/03-execution/execution_study.py`.
