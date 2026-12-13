# H3 Hedge Stability at Current Auction Price

In a minute-by-minute hedge, a positive gamma reduced daily RV in most pairs across all tested formulations, non-zero position sizes, and depths. With a hedge every 15 minutes, the withdrawal depends on the size of the position and the pitch of the RV. In the baseline, at a depth of 1× and a double position, the minute RV increased by 254 out of 256 pairs.

## Hedge frequency and RV step

Base - 40 fundamentalists, 20 chartists, 20 customers, 20 dealers; depth 1×; total dealer position +650 option units. The dealer submits a conditional application, the volume of which depends on the price of the current auction. 256 scenarios from the previous H3, one warm-up day and three days of observation are used. Below in each cell are the number of decreases out of 256 and the average daily RV difference in pp relative to the fixed hedge. RV is averaged in phases within the path.

| hedge | RV 1 min | RV 3 min | RV 5 min | RV 15 min |
|---|---:|---:|---:|---:|
| 1 minute | 256 · −0,1041 | 256 · −0,0504 | 256 · −0,0310 | 255 · −0,0104 |
| 3 minutes | 256 · −0,0231 | 256 · −0,0394 | 256 · −0,0274 | 256 · −0,0100 |
| 5 minutes | 223 · −0,0067 | 256 · −0,0193 | 256 · −0,0245 | 256 · −0,0098 |
| 15 minutes | 47 · +0,0058 | 191 · −0,0023 | 246 · −0,0051 | 256 · −0,0082 |

On the same seed, the previous minute-by-minute rule gave 6/256 decreases from the minute RV and 234/256 from the five-minute one. A direct comparison of the two rules yielded, respectively, 256/256 and 222/256 smaller RVs in favor of the current price. This is the second cohort relative to [First Experience with the Current Price](../h3-current-auction/README.md)Previous experiments with agents and depth have already used this cohort.

## Agent composition, windows and volumes

Nominal depth 1×. In the table, minute-by-minute rebalancing and step RV are 1 minute; the average changes are indicated relative to the fixed hedge. In all of the above configurations, RV decreased in 256/256 scenarios at non-zero position. For all 19 main variants of the number and behavior of agents, 256 decreases were obtained also at RV 3 and 5 minutes, 255-256 at RV 15 minutes. In 72 paired comparisons with the baseline composition, changes in the frequency of decreases were not statistically detected. The magnitude of the decline varied significantly.

| Changed | Average change in minute RV, pp |
|---|---|
| Total number of agents 50/100/200 when rationing total flows and position | −0,1041 / −0,1041 / −0,1041 |
| Windows chartists 5–10 / 10–20 / 20–30 minutes | −0,1033 / −0,1043 / −0,1049 |
| Fundamentalists / chartists 50/10, 20/40, 10/50 at the same size of the application for the participant | −0,0836 / −0,2208 / −0,5195 |
| The same 10/50 with the restoration of the original group volumes | −0,1043 |
| Same 10/50, change only the depth to 0.25× or only the flow limit chartists up to 50 shares | −0,5586 / −0,1017 |
| Total Option Position 0/325/650/1300 | 0 / −0,0572 / −0,1041 / −0,1762 |
| External news 0.5 × 2 × with the previous customer flow | −0,1156 / −0,1045 |
| Customer orders 0.5×/2× with the previous amplitude of news | −0,0944 / −0,1337 |

In the 10/50 experience, reducing the number of suppliers with each application unchanged reduces the actual depth to a quarter of the nominal depth. When controlling the total liquidity and volume of applications, the result is close to the base. At zero position, all three regimes coincided exactly.

**When the result unfolds.** Primary 1× once-in 15 minute RV decreased in the 117, 47 and 2 pairings 325, 650 and 1300 Ones. Primary 1300 unit average height +0.02590 pp, individual 95% Dee [+0,02439; +0,02740]; 231 increase topped 0.01 pp The same large portfolio with minute-by-minute rebalancing yielded declines in all 256 pairs.

**Selection of measurement minutes.** In a minute-by-minute hedge, most of the declines were maintained on the basis of the opening in all major cells. With rare transactions, the dependence is more noticeable. For example, in the base mode, hedge 15 / RV 15 gives 256 decreases and −0.00824 pp when averaging phases, and with one grid from opening, 101 decreases and an average difference of about zero. In the baseline mode of the minute-by-minute hedge, the minute RV decreased in 256 pairs in the penultimate hour (average −0.04193 pp) and 255 in the last (−0.03397 pp). Hourly results are descriptive.

## Depth and schedule selection

With a base population, a +650 position, and a minute-by-minute hedge at each of the 40 depths, the daily RV with increments of 1, 3, and 5 minutes decreased in all 256 scenarios. For the minute RV, the average decrease was 0.22765 pp at a depth of 0.5×, 0.10412 at 1× and 0.00939 at 12×. The last value is less than the operating threshold of 0.01 pp

When comparing schedules directly, the minute-by-minute hedge beat the three-minute hedge at all depths at RV 1 and 3 minutes. With a five-minute RV, every minute beats the three-minute by 0.5-1.5×. At five proven depths 1.75–3× The choice is open. The three-minute round-trip was all three alternatives to 30 depth-tested 3.125× before 12×. In none of these 30 cells did the average gain over each of the three alternatives exceed 0.01 pp at the same time. With an RV of 15 minutes in 38 of 40 cells, the choice between three minutes and alternatives is open; in two, one minute won over three.

## Statistics and reproduction

From 1024 Major comparisons of current and fixed hedges have confirmed most of the declines in the 983 after the Holm correction. Of the 41 unconfirmed cases, 36 relate to hedge 15/RV 1, four to 15/3 and one to 5/ 1. In 603 of the 983 confirmed cells, the average modulus change is less than 0.01 pp. In a separate family of direct comparisons of the current and past delta in 746 cells, a smaller RV more often gave the current rule, in 152 - the previous one, in another 126 the difference is not confirmed. Cells are connected by common seed. These are the results of the scenarios model for positive gamma, not the frequency of similar situations on the stock exchange.

- [Plan and definitions](PLAN.md), [pairing](pairs.csv.gz) and [full-sheet](summary.csv). In the table `wins` means a decrease in the RV of the first mode relative to the second, `lower_001` - decrease strictly above 0.01 pp Individual intervals for averages use 20,000 bootstrap samples of whole seed. For the share, an accurate binomial estimate with an interval is given.
- [Direct comparisons of schedules](schedule_direct.csv), [40-depth results](schedule_winners.csv) and [Coupled changes with respect to baseline composition](population_contrasts.csv). For the average change in relation to the baseline composition, an individual paired t-interval is given, for the change in the share, the exact McNemar test is given.
- [Price engine](engine.py) Uses shock tapes of the previous v5; [numerical](auction_kernel.cpp) Summarize the bids and solve the monotonous price equation. [Checking the engine](verify_engine.py) It matches the minutes with the individual calculation for each participant and the Brent solver. [Mistakes in trajectory and balance](engine_check.json) and [check-in](run_audit.json). At intersections, archival values of fixed and past hedges are used after numerical reconciliation. The biggest difference between recalculated and archived RV is less 0.00000000009 pp

In the catalog of this experiment with the Python dependencies of the project (NumPy, SciPy, pandas) and the C++17 compiler:

```sh
python verify_engine.py
python run.py
python summarize.py
python population_contrasts.py
```
