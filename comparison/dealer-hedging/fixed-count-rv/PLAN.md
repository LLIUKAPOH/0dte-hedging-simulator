# Fixed numbers of call buyers and realized volatility

This is the English translation of the plan written before the fixed-count runs. The analysis is descriptive. The original 64-pair H3 test is unchanged.

## Design

At each depth (0.5×, 1×, 2× and 6×) use the baseline news process and assign exactly 0, 5, 10, 15 or 20 of the 20 dealers to hold long calls. The rest are short. Retain the unequal dealer weights and gross exposure of 650 underlying units. In the [earlier experiment](../mixed-dealer-gamma/PLAN.md), each dealer received an independent probability of buying. Here the headcount is fixed.

Reuse seeds 48000000–48000255 from the [sampling study](../../hedge-frequency-and-rv/h3-schedule-grid-replication/). For each seed, rank 20 random draws from the separate dealer stream (spawn key 79). Assign the first n ranks to the long side. This gives nested groups as n rises. Each dealer retains the same sign for all four sessions. A 50/50 headcount can still leave positive or negative net exposure.

## Measurement

Within each scenario keep the external shocks and dealer assignment fixed. Compare holding the opening hedge with simultaneous updates every 1, 3, 5 or 15 minutes. Dealers use the previous auction price. Discard the first session. Measure RV over the full 390-minute day, the penultimate hour [270, 330) and the final hour [330, 390). The hours correspond to 14:00–15:00 and 15:00–16:00 New York time.

For each window use return intervals of 1, 3, 5 and 15 minutes. Start the grid at the beginning of the window or average over all offsets, retaining any shorter blocks at the boundaries. Compute 100 times the square root of the sum of squared log returns separately for each offset and session. Then average within the seed across the three measured sessions and the selected offsets.

Report the mean paired difference in percentage points (rebalanced minus fixed) and counts of declines, increases and ties. Treat differences within ±1e−12 percentage points as ties. A positive difference indicates higher RV. We expect weaker feedback when long and short exposures nearly offset. We make no new significance claims.

## Checks

Verify group sizes, unique keys, finite outcomes, cash and stock conservation, trading only on scheduled minutes, identical fixed-hedge paths across sign assignments and identical one-minute RV under both sampling rules. Reconcile the all-long and all-short daily results with the original sampling study at each selected depth, schedule and interval. Retain dealer signs, paired observations and summaries separately from baseline v5.
