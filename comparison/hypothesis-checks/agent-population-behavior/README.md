# Sensitivity to agent counts, composition and trading rules

**Reporting scope (§2.2).** All 18 configurations below have at least 100 agents. The released data exclude the 50-agent diagnostic. To preserve the original Holm adjustments, [the analysis](holm_history.py) recovers its contribution in memory. The 54 one-minute tests and 162 longer-interval tests retain the original family sizes of 57 and 171. The configuration `mix10_50` has 100 agents.

H1 and H2 are positive and significant after Holm correction in all 18 configurations at each RV sampling interval. H3 is supported in 0 of 18 configurations at one minute, 17 at three minutes, 17 at five minutes and 16 at 15 minutes. For example, 132 of 256 pairs in `mix20_40` show lower 15-minute RV, but this majority is statistically inconclusive.

## Results by configuration

Dealers rebalance every minute. The first two columns show mean short-gamma contrasts in percentage points (pp) using one-minute returns. H1 compares the effect on daily RV at 0.5× and 2× depth. H2 compares how that effect changes from the penultimate to the final hour across the same depths. The last four columns count pairs with lower daily RV under long gamma at nominal depth 1×, out of 256 pairs per column.

| Configuration | H1 (pp) | H2 (pp) | H3 · 1 min | 3 min | 5 min | 15 min |
|---|---:|---:|---:|---:|---:|---:|
| base | 0.06336 | 0.04252 | 6 | 235 | 234 | 205 |
| size200 | 0.06301 | 0.04247 | 6 | 235 | 234 | 205 |
| mix50_10 | 0.04002 | 0.02526 | 8 | 251 | 250 | 218 |
| mix20_40 | 0.25087 | 0.16814 | 0 | 154 | 156 | 132 |
| mix10_50 | 0.85616 | 0.55200 | 0 | 92 | 97 | 61 |
| mix10_50_normalized | 0.06279 | 0.04271 | 5 | 235 | 233 | 205 |
| trend0 | 0.05004 | 0.04099 | 1 | 228 | 227 | 205 |
| trend0.5 | 0.05696 | 0.04221 | 2 | 232 | 228 | 206 |
| trend2 | 0.07512 | 0.04203 | 7 | 244 | 240 | 208 |
| rev0.5 | 0.07052 | 0.03345 | 12 | 256 | 256 | 241 |
| trend0.5_rev0.5 | 0.06524 | 0.03489 | 7 | 256 | 256 | 241 |
| trend2_rev0.5 | 0.08507 | 0.03690 | 17 | 256 | 256 | 248 |
| rev1.25 | 0.05290 | 0.04392 | 1 | 202 | 202 | 197 |
| trend0.5_rev1.25 | 0.04639 | 0.04402 | 1 | 193 | 197 | 194 |
| trend2_rev1.25 | 0.06632 | 0.04460 | 6 | 215 | 211 | 198 |
| memory5_10 | 0.07075 | 0.04312 | 7 | 240 | 237 | 207 |
| memory10_20 | 0.06034 | 0.04227 | 5 | 234 | 233 | 205 |
| memory20_30 | 0.05616 | 0.04231 | 2 | 233 | 230 | 206 |

## What changes across runs

- **Population.** The baseline has 40 fundamentalists, 20 chartists, 20 clients and 20 dealers. The 200-agent run scales individual orders to preserve aggregate flows and keeps total option exposure at 650 units.
- **Composition.** The two numbers after `mix` count fundamentalists and chartists. With 20 clients and 20 dealers, the 50/10, 20/40 and 10/50 mixes have effective depths of 1.25, 0.50 and 0.25 times nominal depth and chartist order caps of 10, 40 and 50 shares. The normalized 10/50 control restores baseline depth and the 20-share cap.
- **Trading rules.** The `trend` multiplier scales chartist orders. The `rev` multiplier scales the response to the existing price gap while holding the response to fresh news fixed. At 1.25 some agents can correct more than the full gap in one minute. The `memory` range sets the chartists’ exponential moving average periods, initially 3–30 minutes.

**Why the 10/50 mix matters.** At five-minute sampling, 233 pairs show lower RV with both baseline group limits restored. Reducing depth alone gives 50 decreases, raising the chartist cap alone gives 243 and changing both gives 97. In this design the depth reduction alone reverses the majority.

## Measurement and reproduction

Each pair shares news and aggregate client orders. Compare rebalancing with keeping the opening hedge fixed. Average RV across all sampling offsets within each window and across the three post-warm-up days for each seed. H3 shares and share changes use a 0–1 scale. Multiply by 100 for percentages and changes in percentage points. The field `h3_mean_rv_pp` measures the mean RV difference in pp. The field `count_direction` counts positive H1/H2 contrasts or H3 decreases. Intervals are individual. Use `p_holm` for decisions at 5%.

Run `python population_study.py`, `python summarize.py` and `python composition.py` in that order from this directory. The checks cover finite returns, cash and share conservation and matching aggregate client flows. All 18,432 baseline RV values matched the reference archive.

[Plan](PLAN.md) · [Paired windows](pairs.csv.gz) · [Seed contrasts](seed_contrasts.csv.gz) · [Summary](summary.csv) · [Composition plan](PLAN-composition.md) · [Composition results](composition.csv) · [Additional pairs](composition_extra_pairs.csv.gz)
