# Durability of H3 at delta at current auction price

> **Reporting note added after the runs.** Section 2.2 requires at least 100 agents. The original design and archived test families below include a 50-agent debugging run (`size50`). We exclude it from the reported evidence and retain the original Holm adjustment. A mix of 10 fundamentalists and 50 chartists still has 100 agents including 20 clients and 20 dealers.

Plan to the main run. Testing the same hypothesis as in the historical H3 experiments: with a positive gamma, the hedge update yields a lower daily RV than the fixed hedge in most non-zero pairs. From previous experience, it is known that at a depth of 1×, 650 option units and minute-by-minute trading, the current rule gave a decrease at RV 1 and 5 minutes on a separate sample of 89,000,000–89 000 255.

## Modes and paths

For direct comparison with previous stresses, take their 256 seed 48,000,000-48,000 255 again. It's one cohort that's common to all the panels. Comparison of three modes within one seed and configuration: fixed initial hedge, original v5 with delta at the previous price, new hedge with delta at the current price. We keep the conditional position of each branch at the opening, its strike, term, previous EWMA variance and settlement rules at maturity. One warm-up day, then three full trading days. News and customer innovation and day-to-day scale are common within each pair. When the shock scale changes, only the corresponding multiplier changes. When the number of customers changes, the total implementation of the normalized flow is maintained.

When rebalancing for a positive option position U, the auction price and the dealer’s demand are jointly decided. To change the log price x, the inclination of suppliers L, other demand at x=0 equal to A, and the shares of dealers H, the equation is of the form Lx + H + UΔ(x) − A = 0. It's strictly monotonous. In the absence of a deal, the usual auction continues. The change in the new price affects the following minute states of all participants.

## Panels

For each configuration, we trade synchronously on schedules of 1, 3, 5, 15 minutes from the opening and measure RV regardless of the schedule in increments of 1, 3, 5, 15 minutes.

- **Depth.** All 40 previous points are 0.5-12×. Basic population 40/20/20/20, U = 650.
- **Agents.** At a nominal depth of 1× and U=650, we take [19 previous configurations](../../hypothesis-checks/agent-population-behavior/PLAN.md) - base, 50/100/200 agents, replacement fundamentalists chartists, group volume rationing, aggressiveness of both types and its combinations, memory intervals chartists 5-10, 10-20, 20-30 instead of 3-30 minutes. Add two descriptive cells for the 10/50/20/20 composition to see separately the impact of the liquidity and filing size of chartists. The actual depth when replacing agents without rationing varies.
- **Volumes.** At 1× and the base composition, the total position of dealers U = 0, 325, 650 or 1300 option units. At zero, all three modes must coincide. In addition, one change the size of the random client flow (0.5× and 2×) or the amplitude of the public news (0.5× and 2×), keeping U=650. Common base cells are counted once.

In each session, openings and closings are included in the grid of each phase, with incomplete blocks allowed at the edges. Of the block log returns, we consider RV as a percentage; the target results are after averaging RV over all phases and three days within seed. The opening grid is descriptive. For 21 population configurations with a minute-by-minute hedge, two full hours are described separately [270, 330) and [330, 390) with local phases within each window.

## Comparisons

1. For unique day-to-day phase-averaged cells with U>0, the primary family is one-way accurate signs tests (current vs. fixed). The second family is two-way pair tests of signs (current against the past). Each family has its own Holm correction at 5%. Two extra cells at 10/50 are descriptive. The previous rule with respect to fixed is shown as a guide.
2. For the base 40 depths separately compare the new hedge every three minutes with 1, 5 and 15 minutes on the same price shocks and each step of the RV. A family of 480 bilateral tests, Holm 5%. Winning over all is a significant majority in one direction in all three comparisons. This family refers only to positive gamma and phase ratings.
3. For 18 deviations from the base population in a standard minute-by-minute hedge, the decline indicators for the current hedge are comparable to the base configuration at each seed and the RV step (McNemar’s exact pair test, Holm over 72 comparisons). We will also show the change in the average effect relative to the base.

The tables show the number of decreases, coincidences and increases, changes in excess of 0.01 pp on the sides, the average difference. Confidence intervals are individual; the bootstrap chooses the whole seed. Days, phases, and depths do not increase the number of independent observations. All depth ranges refer to the investigated points of the grid. We will check the values of the staff rule from the previous paired data, zero position, grids and a new independent solver solution on the selected stress trajectories.
