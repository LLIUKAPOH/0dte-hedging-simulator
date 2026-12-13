# How Valuation of Volatility for Delta Changes the Hedge Effect

Own valuation of volatility in v5 restrained the minute exposure of hedge. When the dealer was given volatility from the fixed hedge pair market, the positive gain to the last hour with negative gamma nearly doubled. With a positive gamma, the average effect sign changed at a five-minute step, although volatility still decreased in most pairs.

## Comparison on shocks alone

Dealers recalculate the volume of the bid every minute at the price of the previous auction of their branch. Entrance to delta is a variance estimate known by the beginning of this minute. The proprietary EWMA v5 is updated after the trade as 0.97 × former variance + 0.03 × square of actual motion with the original lower limit. The measured RV is then counted from the realized motions of the branch itself.

- **Your EWMA** It reproduces v5.
- **EWMA monitoring** Taken before each auction from a fixed pair of branches of the same depth, including the valuation at the opening of the contract. The tape is formed on the same external shocks. This is a counterfactual intervention to assess feedback.
- **At the opening** The dealer uses his own EWMA throughout the trading day, which is known to him by his opening. Actual yields continue to update the EWMA for the next opening.

One fixed control at each depth fits all options, as boundary share transfers do not change price and intra-day fixed dealers do not trade. H2 is the difference between 0.5× and 2× in the strengthening of the hedge effect in the last hour relative to the previous one, gamma is negative. H3 considers the fraction of daily RV decreases at a depth of 1× with positive gamma. To compare the values, we additionally consider the average effect of active hedge against fixed. 256 paired scenarios, 1 warm-up session, 3 evaluation sessions. For RV5, average all five phases within scenarios, keeping the edges of each window.

| Indicator | Your EWMA | EWMA monitoring | At the opening |
|---|---:|---:|---:|
| H2, minute RV, pp | +0,04067 | +0,07985 | +0,06402 |
| H2, five-minute RV, pp | +0,03386 | +0,06045 | +0,05045 |
| Average hedge effect at +γ, minute RV, pp | +0,04636 | +0,14346 | +0,10368 |
| Number of minute RV decreases out of 256 | 2 | 1 | 3 |
| Average hedge effect at +γ, five-minute RV, pp | −0,01851 | +0,01209 | −0,00170 |
| Number of decreases of five-minute RV out of 256 | 224 | 182 | 189 |

## Quantity and uncertainty

For the two pre-named averages, take the difference "EWMA control minus its EWMA". Minute H2 grew up 0.03918 n. (95% Dee 0.03003…0.04834, Holm-adjusted p 7.83 × 10⁻¹⁵). In 118 pairs, the growth exceeded 0.01 pp, in 22 the decrease exceeded 0.01 pp The average minute effect of the +γ grew up 0.09710 n. (0.07156…0.12264, Holm-adjusted p 2.31 × 10⁻¹²). Growth exceeded 0.01 pp in 97 pairs, decrease in 4. Median difference in the second case +0.00437 pp Major changes in scenarios have a significant impact on the average. Intervals and an additional bootstrap by independent seed are given in [family of primary inspections](../primary_family.csv).

At +γ and EWMA control, the five-minute RV decreased in 182 pairs, of which 173 decreased more than 0.01 pp. At the same time, 74 pairs of RV increased, of which 65 grew more than 0.01 pp. The total increases outweighed the total decreases. Point 95% binomial interval for the share of decreases of 65.1-76.6%. In this test, the share estimate and the average answer different questions. Values when the signal is frozen at the opening and incisions by RV5 are descriptive.

## Reproduction

From the root of the project:

~~~sh
.venv/bin/python comparison/hypothesis-checks/six-defense-checks/04-volatility/run.py
.venv/bin/python comparison/hypothesis-checks/six-defense-checks/04-volatility/verify.py
~~~

For the second command, you need the saved thresholds from Check 6. [General plan](../PLAN.md), [paired RV on windows and seed](pairs.csv.gz), [Effects of active hedge and share of decreases](levels.csv), [direct comparison of rules](changes.csv), [Primary contrasts according to seed](primary_seed.csv). All RV values are expressed as a percentage for the corresponding window, their difference in pp. Lower and higher columns count strict changes in each direction, lower_001 and higher_001 - beyond ±0.01 pp.

The implementation uses a design feed of external shocks and an aggregated form of v5 clearing. [Reconciling the base](audit.json) Verifies the returns and applications for a full-time 100-agent engine. [Independent verification of amended rules](full_agent_audit.csv) play them in full function v5 in memory for five seed, taking into account the balances of agents. The maximum difference in returns was 2.24 × 10⁻¹³ or less in absolute terms. Trading decisions, variance tapes, trade sizes and residual delta within the tolerances from check.py also matched.
