# Repeat applications at intermediate depths

Prior to the calculation, one additional pair of 0.75× and 1.5× was selected between the original 0.5× and 2×, on opposite sides of the 1× application source. Check whether the positive contrast of depths is maintained and how much it changes when repeating one tape instead of recalculating the hedge at the market's own price.

Use the same 256 seeds, frozen v5 parameters and saved dealer orders as the original replay. Dealers have negative gamma and rebalance every minute. Within a seed, hold news and client orders fixed. At each depth compare the fixed hedge, rebalancing at local prices and orders replayed from 1×. Use one- and five-minute returns and the original boundary rules. Average RV across offsets within each day and then across the three post-warm-up days per seed.

For each mode, consider the increase of RV relative to the fixed hedge and subtract the increase of 1.5× from the increase of 0.75×. For the usual hedge, repeat and their pair difference, we show the average of 256 seed and the individual 95% t-interval. Working scale of difference is 0.01 pp This is a descriptive test on the previous sample. The original core test and its Holm correction are retained separately.

Implementation checks include accurate tape recovery by 1×, reconciliation of conventional and fixed branches with the base engine on the first four seed for each new depth, and reconciliation of the results with the stored paired RVs.
