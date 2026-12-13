# H2 Resistance to Intraday News Profile

On the same 256 scenarios, H2 remained positive with a flat news profile. H2 measures how much more the increment to RV from the minute-by-minute hedge increases from the penultimate hour to the last at a depth of 0.5× compared to 2×. Gamma is negative. The overall expected variance of external news for the day is the same.

| Profile | H2 at minute RV, pp | Individual 95% CI |
|---|---:|---:|
| SPY | 0,04252 | [0,03559; 0,04946] |
| All day smooth | 0,03942 | [0,03275; 0,04610] |
| Only aligned the last two hours | 0,04114 | [0,03430; 0,04798] |
| The last two hours have been reversed | 0,04010 | [0,03334; 0,04686] |

At full alignment, the pair difference from the original H2 is −0.00310 pp, 95% CI [−0,00835; +0,00216], p. Holm 0.247. H2 is positive for 183 of the 256 scenarios. At RV steps 3, 5 and 15 minutes, the average H2 is also positive for all four profiles. In the original profile, the average square amplitude of news in the last hour is only 1.7% higher than in the penultimate. Hence the conclusion about sustainability for proven seasonality options. The other parameters and model mechanisms are fixed.

[Plan](PLAN.md) · [Basic tests](primary.csv) · [All steps and pairing differences](summary.csv) · [Half-hour multipliers](profiles.csv) · [H2 according to scenarios](seed_h2.csv) · [Levels of hourly RV](window_pairs.csv).

From the root of the project: `.venv/bin/python comparison/hypothesis-checks/h2-news-seasonality/run.py`. The calculation compares all 1024 original contrasts with previously stored values. The maximum discrepancy in the inspection was 5.55 × 10⁻¹⁶ pp
