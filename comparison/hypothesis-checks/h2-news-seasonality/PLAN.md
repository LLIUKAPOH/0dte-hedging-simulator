# H2 and intraday seasonality of public news

Plan before launch. Repeat H2 in frozen v5 at the same 256 seed 48000000–48000255: negative gamma, minutely hedge against fixed, depth 0.5× and 2×. Four sessions, the first one is warming up. In each scenario, all conditions receive the same initial random numbers. The intervention is effective from the opening of the first day; the model is not recalibrated. The scale of daytime shocks, the distribution of t(5), the proportion of immediate response and the customer flow are initial.

Four amplitude profiles of 13 half-hours:
- Spy – frozen SPY profile;
- flat: 13 units;
- flat_close – the first nine blocks are saved, the last four are replaced by a common square multiplier of these four;
- swap_hours - pairs of half hours 14:00-15:00 and 15:00-16:00 are reversed, the order inside the hour is the same.

Under all conditions, the average square of normalized multipliers is equal to one. This equates the expected total variance of external news per session at a given daily scale; the actual energy of a particular tape and RV prices may vary.

In the full hour window, we consider RV in terms of returns with increments of 1, 3, 5, 15 minutes with all phases and shortened extreme blocks. First, the average of the days and phases inside the seed. E is active RV minus fixed. H2 is the difference (E of the last hour minus E of the penultimate) at a depth of 0.5×minus the same difference at 2×. A positive value means a stronger strengthening of the hedge effect to close in the small market.

The two main checks at minute RV are H2(flat)>0 and the pair contrast H2(flat)−H2(spy) is different from zero. Single-sample t-tests on seed, Holm correction on two checks, family level 5%. Double-sided 95% intervals are individual. Other profiles and steps are descriptive. Prior to interpretation, all 1024 source H2s are compared by seed to the archive table (tolerance 1e−13 pp). Save profiles, paired RV, H2 by seed and summaries.
