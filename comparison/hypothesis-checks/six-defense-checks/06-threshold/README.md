# Three-minute timer and hedge when exceeding the threshold

When dealers reacted to the size of the hedge error, they left a smaller residual delta in the portfolio with a comparable number of trades. They traded more volumes. With both gamma signs, the five-minute RV market averaged slightly higher than the three-minute timer.

## Selection on a separate sample

1× depth, 650 call units, the same sign for all dealers. With a timer, dealers update the hedge in minutes 0, 3, ..., 387. Under the threshold rule, before each auction, the total required position in the shares is calculated at the past price available to EWMA and the time to expiry. They completely close the deviation from the desired position when its module is strictly above the threshold. With a uniform sign and proportional positions, this is equivalent to individual thresholds proportional to the weight of the dealer. Both rules and fixed control are involved in comparisons.

At 128 training seed, the threshold was selected separately by signs solely by the number of non-zero intraday updates. Non-zero trading means the value of the aggregate transaction more 10⁻⁹ stocks. Initial and final transfers of shares outside the auction are excluded. The first order after the initial hedge is zero. Deep in money or out of money, the numerical delta can almost stop changing, so the actual timer frequency is slightly below 129 trades per day. Unit of account - auction with a general application of dealers.

The initial grid in shares is 0, 1, 2, 4, 8, 16, 32, 64, 128, 256, 650. Next, we divide the interval in half up to ten times, at the boundaries of which the frequency difference changed the sign. At several intervals, select the nearest to the target number tested border, with equality, the smaller left end. The result is from the tested thresholds with a minimum deviation, with an equality of less. The monotony of the results outside the tested points is not required for selection.

At −γ, the threshold of 11.7890625 shares is fixed, the average frequency is 127.146 against 127.167 for the timer. At +γ threshold 11.6640625 shares, frequency 127.169 vs 127.159. The thresholds and hash of the training table are written to the disk before calculating the 256 test seed. In the new scenarios, the permissible frequency deviation was 5%.

## Results from the test sample

| Indicator | −γ, timer | −γ, threshold | +γ, timer | +γ, threshold |
|---|---:|---:|---:|---:|
| Updates per day | 127,26 | 124,55 | 127,26 | 126,74 |
| Total turnover, shares per day | 2 129 | 2 966 | 2 132 | 3 149 |
| Average absolute residual delta, shares | 13,26 | 11,37 | 13,37 | 11,72 |
| Average minute RV per day, % | 0,99878 | 1,00254 | 0,99765 | 1,02276 |
| Average five-minute RV per day, % | 1,02224 | 1,02821 | 0,95833 | 0,96710 |

In new scenarios, the average number of trade auctions diverged from the timer by −2.13% at −γ and −0.41% at +γ. In both cases, a given permit has been obtained. Coincidence refers to the average frequency. In individual scenarios, the threshold rule can significantly change the number of transactions.

The primary comparison is the difference in the five-minute RV "threshold minus timer." Primary −γ meanness +0.00596 pp per day (individual) 95% Dee +0.00488…+0.00705, Holm-adjusted p 5.02 × 10⁻²²). Primary +γ equal +0.00877 n. (+0.00704…+0.01050, Holm-adjusted p 1.73 × 10⁻¹⁹). Both averages are less than the design benchmark of 0.01 pp For +γ, the interval includes this reference point. Of the 256 pairs, 215 increases and 41 decreases were obtained at −γ, and 206 at +γ 50. Growth of more than 0.01 pp was met in 52 and 63 pairs, respectively. There were no decreases greater than 0.01 pp in these two direct comparisons.

For long dealers with a relatively fixed hedge, the five-minute RV decreased by 256/256 pairs at the timer and 223/256 at the threshold. At short dealers, both strategies boosted the five-minute RV in all 256 pairs. For minute RV, turnover and risk estimates are descriptive. Post-auction residual delta is expressed in shares. The actual position after the exercise plus delta options is taken into account, recalculated at the new price, the updated EWMA and the remaining time. Measure every minute until the last auction, after which the contract is repaid. Project RV is calculated with phase averaging and both session edges.

In the production, two complete rules are compared. They change the trading minutes and the size of the trades. The effect of selecting a minute at the same turn cannot be evaluated in this experiment. Risk is measured by local sensitivity to a stock. Cash costs, returns and optimal schedule for a real dealer were not evaluated here.

## Reproduction

From the root of the project, sequentially:

~~~sh
.venv/bin/python comparison/hypothesis-checks/six-defense-checks/06-threshold/run.py fit
.venv/bin/python comparison/hypothesis-checks/six-defense-checks/06-threshold/run.py evaluate
.venv/bin/python comparison/hypothesis-checks/six-defense-checks/04-volatility/verify.py
~~~

[General plan](../PLAN.md), [check-outs](calibration.csv), [seedboard](calibration_counts.csv.gz), [thresholds](locked_bands.json), [test-panel](pairs.csv.gz), [levels](levels.csv), [pairing](changes.csv), [primary differences in seed](primary_seed.csv), [Holm correction and bootstrap](../primary_family.csv). The test panel distinguishes three rules in the schedule column. The trades and turnover fields give the daily number of trade auctions and shares in them, residual - the absolute residual delta by minutes. All metrics are averaged inside the seed.

[Reconciliation of timer and fixed control](audit.json) It uses a previously tested full engine, and [reconciliation of the threshold strategy](full_agent_audit.csv) It repeats it minute by minute for five seed in full 100-agent v5 memory. In the threshold rule, all minutes of trading coincided. Maximum absolute difference of returns is less 1.9 × 10⁻¹⁴.
