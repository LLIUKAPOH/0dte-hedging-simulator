# H2 under alternative intraday news profiles

H2 remains positive when news intensity is constant throughout the day. We compare the same 256 short-gamma scenarios across four profiles, holding total expected daily news variance fixed. H2 measures how much more the effect of minute-by-minute hedging on RV rises from the penultimate to the final hour at 0.5× depth than at 2×.

| Profile | H2 at one-minute sampling (pp) | Individual 95% CI |
|---|---:|---:|
| SPY | 0.04252 | [0.03559, 0.04946] |
| Flat all day | 0.03942 | [0.03275, 0.04610] |
| Flat in the last two hours only | 0.04114 | [0.03430, 0.04798] |
| Final two hours reversed | 0.04010 | [0.03334, 0.04686] |

With a flat profile, the paired change from baseline is −0.00310 pp (95% CI −0.00835 to +0.00216, Holm-adjusted p = 0.247). H2 is positive in 183 of 256 scenarios. Mean H2 is also positive for all four profiles at three-, five- and 15-minute sampling. In the original profile, mean squared news amplitude in the final hour exceeds that in the preceding hour by only 1.7%. This check holds other parameters and mechanisms fixed.

[Plan](PLAN.md) · [Basic tests](primary.csv) · [All intervals and paired differences](summary.csv) · [Half-hour multipliers](profiles.csv) · [H2 by scenario](seed_h2.csv) · [Levels of hourly RV](window_pairs.csv).

Run `python comparison/hypothesis-checks/h2-news-seasonality/run.py` from the repository root in the v5 environment. The script compares all 1,024 original contrasts against the archive. The maximum discrepancy was 5.55 × 10⁻¹⁶ pp.
