# Daytime P&L update hedge every 5 and 15 minutes

At a depth of 1×, dealers have a higher average P&L on a 15-minute schedule, and a smaller range of daily results on a 5-minute schedule. P&L is the change in the value of money and shares, taking into account options calculations. The unit is model money per session. Inside each pair, external shocks, agent memory windows and position sizes are recorded. The three days after heating are averaged within each of the 256 seed.

| gamma dealers | Average P&L Group, 5 → 15 min | Standard deviation by day, 5 → 15 minutes | Doubles winning 15 minutes, individual 95% CI |
|---|---:|---:|---:|
| Negative | −34,02 → −28,75 | 100,37 → 108,78 | +5,27 [1,78; 8,77] |
| Positive | −58,00 → −52,91 | 96,93 → 101,57 | +5,09 [2,59; 7,59] |

With a negative gamma and a depth of 0.5×, the average result changes sign (−4.77 → +10.03). With a positive gamma at the same depth, 15 minutes yield both a smaller average loss and a slightly smaller observed spread. The risk comparison for daily standard deviations is descriptive.

## The remaining participants 1×

The slower half of the fundamentalists, on average, earned about half of their earnings 13 on the day of the event against approximately −2 The fast one. The paired intervals of the differences are wide and include zero. Simultaneously with the reaction, the fundamentalists change the size of the application and the constant shift in the assessment. In chartists with negative gamma, the long half of the periods was ahead of the short by 0.68 at 5 minutes and 0.55 at 15 minutes. With a positive gamma score of +0.40 and +0.51; the first interval includes zero, the second lower limit +0.07. Comparisons are descriptive. A separate random stream of customer shares gave about −190 on the group in all four cases.

[Plan](PLAN.md) · [Groups](groups.csv) · [All agents with their parameters](individual.csv) · [Half of the groups](paired.csv) · [Paired schedule differences](direct.csv) · [Customer and Dealer P&L Components](components.csv) · [Day briefcases](daily.npz).

The team from the root of the project: `.venv/bin/python comparison/dealer-hedging/agent-pnl/schedules/check_schedules.py`. A daily baseline check panel is required in the parent directory. Each line of the archive configuration indicates depth, gamma, and hedge interval; 0 stands for fixed initial hedge. In direct.csv, the difference is first minus second. All modes use three depths and both characters, which gives 24 configurations, including the previous 0 and the previous ones 1. On the two seed of each new mode, all the original outputs exactly matched the schedule engine. On the whole array, the maximum absolute inconsistency of the amount of daily P&L 100 agent — 3.06 × 10⁻⁸ or less.
