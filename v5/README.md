# v5 · Faster response to public news

The final model repeats H1–H3 with the calibration from the separate autocorrelation study. The immediate response to a new public signal rises from 77.10% in v4 to 91.94% in v5. The response to the existing gap between fundamental value and price stays at 77.10%. The news amplitude falls from 1.093945 to 0.987480. The comparison measures the joint effect of these changes. Both versions share the daily volatility process, Student t innovations with five degrees of freedom, dealer rules and auction mechanism.

**Research question.** H1, the principal hypothesis, compares the daily hedging effect at 0.5× and 2× depth. H2 and H3 are auxiliary hypotheses about the final hour and long gamma. The [protocol](docs/PROTOCOL.md) records the original priorities and the common three-test Holm adjustment.

## Run the model

Run these commands from the v5 directory with Python 3.12.

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v
python experiment.py
python support/compare_releases.py
~~~

Trace a single scenario with `python support/stage.py --seed 20261122 --depth 0.5 --gamma -1 --output trace.csv`.

Both entry points load the news response from `settings.fitted()`. The model runs offline and checks the hashes of the [parameter file](data/news_response.json) and its calibration inputs. The baseline autocorrelation matches the [saved validation result](data/option_free_validation.csv) of 0.0289214461.

## Comparing v4 and v5

We match the two versions on seed, depth, gamma sign and hedge rule. Within each of 64 seeds (20261122–20261185), all 20 configurations use the same external shocks. Each run has one warm-up session and three measured sessions. The frozen v4 results are in `reference_v4/`. We test the three hypotheses within each version using the [original protocol](docs/PROTOCOL.md) and the Holm correction at 5%. For the differences between versions we report descriptive 95% intervals from 20,000 paired bootstrap resamples of whole seeds.

| Outcome | v4 | v5 | Difference (v5 − v4), 95% CI |
| :--- | ---: | ---: | ---: |
| H1 · Daily hedging effect at 0.5× minus 2× depth, negative gamma (pp) | 0.06672 | 0.06207 | −0.00465 [−0.00658, −0.00317] |
| H2 · Change in that gap from the preceding to the final hour (pp) | 0.03651 | 0.03670 | +0.00019 [−0.00189, +0.00196] |
| H3 · Share of pairs with lower RV at 1× depth, positive gamma | 13/64 (20.31%) | 1/64 (1.56%) | −18.75 pp [−28.13, −9.38] |

The H1 estimate fell by about 7%. H2 changed little. Both remained significant in v5, with Holm-adjusted p-values of 2.16 × 10⁻¹⁸ and 1.13 × 10⁻⁶. Neither version supported H3. Of the 13 pairs with lower RV in v4, one retained that direction in v5. None of the other 51 switched to lower RV. Under positive gamma at baseline depth, the median effect rose from +0.0104 to +0.0260 percentage points.

[Paired comparisons](results/comparison.csv) · [Tests](results/tests.json) · [Scenario data](results/replications.csv) · [Five depths](results/sensitivity.csv) · [Figure](results/effects.png)
