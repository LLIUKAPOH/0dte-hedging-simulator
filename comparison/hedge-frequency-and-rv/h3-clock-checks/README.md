# Hedge watches and RV measurements in model v5

Basic [depth-sheet](../h3-rv-depth/Depth%20and%20hedging.html) shows the result in synchronous dealer transactions and observing prices from the opening. This directory examines two separate solutions. In the first experiment, the researcher shifts the minutes of measurement on an already constructed trajectory. In the second, the minutes of dealer transactions change, so prices also change.

| Experiment | Conditions | Description, data and launch commands |
|---|---|---|
| Shifting the observation grid | Positive gamma, depth 1×, 256 previous scenarios, 1/3/5/15 minutes | [All phases, two ways of processing session boundaries](README-phase.md) |
| Independent replication | Positive gamma, depths 1× and 6×, 256 new scenarios | [Six pre-selected destinations, thresholds 0 and 0.01 pp](README-phase.md#independent-random-trajectories) |
| Separation of dealer schedules | Positive gamma, 1×, 256 Previous scenarios, transaction intervals 3/5/15 minute | [Synchronous and spaced schedules, decomposition of variance change](README-mechanism.md) |
| Checking negative gamma | Selected phases at 1×, extreme price movements at 0.5× and 12× | [Conclusions, both tables and start command](negative-sanity.md) |

256 previous scenarios have the same numbers in all tests. Three days are aggregated within a single scenario. Percentage points refer to daily realized volatility. The decomposition of minute squares and products is expressed as a percentage in the square.
