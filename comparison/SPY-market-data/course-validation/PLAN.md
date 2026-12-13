# Verification of v5 lectures and seminars 11-12

Plan of December 13, 2026, until the calculation of new options. This is an additional diagnosis of an already recorded model. Initial H1–H3 results and combined daily estimates from `../daily-stylized-facts/` We're famous. Parameters based on the results of this test are not selected.

## Market comparison

1. Compare the first 252 full SPY sessions starting on April 1, 2024 (after the last quarter involved in choosing the duration of activity) with 64 years v5 at a depth of 1×. Raw materials and checksum are given in `../news-response-calibration/data_audit.py`. Demand all 390 different minutes from 09:30 to 15:59 New York time. Shortened or incomplete sessions should be excluded in whole, omissions should not be filled. Measure the lag by the remaining sessions. The return per day is equal to the logarithm of the closing-to-opening ratio. For SPY and simulator, exclude night movements.
2. Take annual data `../daily-stylized-facts/daily.npz` For both gamma signs in a minute-by-minute hedge. To control, conduct 64 runs with a fixed hedge on the same scenarios 87,000,000–87 000 063. Compare the yield, volume of auctions and RV with the archival background without options. In v5, opening and closing transactions take place outside the auction. The run includes 253 sessions of 390 minutes, the first is excluded.
3. For each path before rounding, calculate the standard deviation of daily log returns with the T divisor multiplied by √252, the ordinary courtosis (norm 3), the correlation of returns on the lag 1, the correlation of their modules on lags 1, 5 and 20, and the correlation of yields today with the module of tomorrow. The basic definition of the module corresponds to the facts function of the seminar 12. Save also the option with centering before the module from the seminar 11. Show the average and sample standard deviation in 64 ways. Days of different runs are not connected.
4. For a benchmark take 64 independent Gaussian series of 252 days, with zero average and scale daily yield SPY, NumPy generator with seed 113700. It's a statistical benchmark. For comparison with the occupation, use also a number of GSPCs from the educational stockdata.csv, at closing prices. His period and nightly movements are different from the main check.
5. Check the autocorrelations of yields and their modules up to lag 20, volume inertia, correlation of daily volume with RV, change in cortosis during the transition to 21 sessions. For the latter indicator, combine 12 non-overlapping blocks on a path along 64 paths, as in archival diagnostics. Distinguish the combined moment and the average of individual estimates. To simultaneously check linear correlations, use an archived 95% band with a bootstrap of entire paths.

## Disconnection of mechanisms

Compare annual controls with four options on the same scenarios. Each contains 100 agents, an auction, a depth of 1×, a reaction to the news, its amplitude, a profile of the day and random streams. Only these elements change.

- Replace standardized t(5) news with normal variance.
- Remove the memory between days (φ = 0) and keep the daily multiplier distribution.
- Make the daily multiplier constant (M = 1).
- Combine normal news and M = 1.

Compare minute and day cortosis, correlations of modules, volumes and lever effect. Evaluate the pair changes by annual trajectories. These are descriptive comparisons without the selection of meaningful lines. Options test what properties arise from a given shock stream.

## Transfer to the main experiment

For 64 other paired scenarios (113,700,000–113,700,063), repeat the original H1–H3 twice, in v5 and with normal news at M = 1. For H1 and H2 take −γ by 0.5× and 2×, for H3 take +γ by 1×. Each branch uses 100 participants, four sessions of 390 minutes with the exception of the first, hedge at the previous price each minute or hedge from the opening. Primary definitions, one-sided tests and individual 95% intervals are followed by `v5/docs/PROTOCOL.md`. Check the average pair contrasts H1 and H2 vs. zero and the proportion of decreases H3 vs. 1/2. Apply one Holm correction to six checks at a family level of 5%. Save pair effects, statistics, asymmetry and bootstrap intervals. Comparing two solutions does not, by itself, test the equality of effects.

## Implementation audits

Compare the calculation with the basic results of the initial scenarios. Check the number of agents, the length of runs, the match of heating with the implementation of v5, the finiteness of values, the preservation of total money and shares and the coincidence of archive series. Save code, parameters, aggregates and data for each scenario. Price series SPY and GSPC in the catalog do not copy.

## Supplement before calculating minute indicators

The daily results and outcomes of the six additional tests are already known. To compare the minute and day horizons on the same data, repeat three annual configurations with fixed and two dynamic hedges. For each of the 64 scenarios and one comparable SPY year, we measure the usual minute kurtosis, the fraction of minutes above the three standard deviations of its session, the correlation of neighboring yields and their modules, and the fraction of minute movements that changed the sign. Couples are eliminated overnight. Output the average daily RV at steps 1 and 5 minutes, for 5 minutes save the opening and closing in each of the five phases. We check each daily amount, RV and volume against the archive, compare the amount of deposits in yield, cumulative returns with prices, no deals in a fixed hedge and balances. This is a diagnosis without additional hypotheses.

## Supplement before checking the length of the row

The annual results are already known. We check how much the conclusion about autocorrelations of modules depends on the length of the time series. Take 32 new independent paths v5 with fixed hedge by 1×, numbers 113 720 000-113 720 031. One warm-up day and 2,305 consecutive full sessions without restarting in-path. We count the same seven daily values for the first 252 days of each journey and all the way. Keep individual estimates, average and spread for both lengths. Add 32 normal series of 2,305 days with the volatility of the training series, NumPy generator with seed 113720. The training GSPC from the note 11 is the same only in the length of the series, as it has night movements and a different era. We don't change v5. This is an additional sensitivities assessment without new decisions about significance.
