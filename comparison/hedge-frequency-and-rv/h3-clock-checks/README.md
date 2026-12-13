# Hedge timing and RV sampling in v5

The [depth table](../h3-rv-depth/Depth%20and%20hedging.html) uses synchronous trading and samples prices from the open. Here we separately change the measurement times on existing paths and the timing of dealer trades. Changing trade times also changes the price paths.

| Experiment | Conditions | Description, data and launch commands |
|---|---|---|
| Shifting the observation grid | Positive gamma, depth 1×, 256 previous scenarios, 1/3/5/15 minutes | [All phases, two ways of processing session boundaries](README-phase.md) |
| Independent replication | Positive gamma, depths 1× and 6×, 256 new scenarios | [Six predicted directions and thresholds of 0 and 0.01 pp](README-phase.md#independent-random-trajectories) |
| Staggered hedging | Positive gamma, 1×, 256 earlier scenarios, hedge intervals of 3, 5 and 15 minutes | [Synchronous versus staggered trades and the variance decomposition](README-mechanism.md) |
| Checking negative gamma | Selected phases at 1×, extreme price movements at 0.5× and 12× | [Conclusions, both tables and start command](negative-sanity.md) |

We reuse the same 256 scenario IDs across the original comparisons and average three days within each scenario. Changes in daily realized volatility are in percentage points (pp). The variance decomposition uses squared percentage points (pp²).
