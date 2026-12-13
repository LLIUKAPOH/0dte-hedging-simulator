# H3 under two application rules

The plan is written before the run on new scenarios. Check the initial H3 at positive gamma and depth of 1×. In all dynamic modes, 20 dealers trade synchronously every minute, including the last minute auction before cash redemption. The only difference is the price in Delta.

## Paired trajectories

256 seed 89000000 before 89000255 inclusive. For each seed, the same public news, customer requests, and daily scales are shared across all three trajectories. We use the frozen parameters v5. One warm-up day and three observation sessions. At each opening, a new call series with a strike equal to the opening price of the corresponding branch. The initial entry and closing procedure are followed by v5.

1. **Fixed control.** The dealer sets a hedge at the opening and keeps it until it closes.
2. **The past price.** Canonical every minute hedge v5. The target position is determined by the price before the auction.
3. **The current price.** The dealer submits a conditional application setting the target position at each possible price. The price is determined together with the size of the application in the same auction. In both dynamic branches, the delta calculation uses the variance and time to maturity already known before the auction. The current yield will update the variance for the next auction.

Let x be the change in the log price, L be the total inclination of fundamentalist bids, A be the total demand of the rest of the participants at x = 0, H be the current dealer shares, U = +650 be the signed option position. Then L x + H + U Δ(S_prev exp(x) − A = 0. With positive U, the left side increases sharply; the root is unique and lies between (A−H−U)/L and (A−H)/L. We will check the compliance of the resolved price with the usual clearing of executed orders, the target position at the actual price and the preservation of shares and money.

## Measurement and statistics

The daily RV in percent is 100 × root of the sum of the squares of the log returns of the blocks. In step 5 minutes, take the average of five daily RVs with 0-4 shifts, including opening and closing in each phase. Step 1 minute phase one. Then we average the three days inside the seed. Estimates with one grid from the opening are descriptive.

Basic family of six checks, Holm correction, level 0.05. In each of the two steps, the RV compares each dynamic rule with a fixed control with a one-way accurate sign test (H3: the fraction of decreases among non-zero pairs is more than half). Separately, on the same two steps, we compare the current price directly with the previous one with a two-way accurate test. The difference is always RV of the first mode minus RV of the second. For each pair of modes, we show the number of decreases, increases and coincidences, the number of shifts greater than 0.01 pp separately in each direction, the average change and individual 95% intervals on the independent seed. We do not consider the days and phases as independent observations. The threshold of 0.01 pp is descriptive.
