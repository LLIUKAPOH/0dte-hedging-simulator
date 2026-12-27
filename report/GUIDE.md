# Reproduction and experiment guide

**Kondratev Makar · Charikov Nikita · Velikih Igor**<br>
HSE University · Faculty of Computer Science · Financial Mathematics · December 2026

[Study overview](../README.md) · **[Full report (English)][report-en]** · [Full report (Russian)][pdf-ru] · [Mini report (Russian, 3 pages)][mini] · [Interactive tables (Russian)](https://lliukapoh.github.io/0dte-hedging-simulator/H3-depth.html)

[Reproduce the results](#reproduce-the-results)  ·  [Find an experiment](#report-guide)  ·  [Compare model versions](#model-versions)

Does delta hedging amplify or dampen stock price movements on expiration day? We run two markets with identical news and client orders. In one, dealers rebalance every minute. In the other, they hold their opening hedge until the close.

**When dealers sold calls (negative gamma)**, rebalancing raised daily realized volatility (RV) by 0.07022 percentage points in the shallow market and 0.00815 in the deep market. **When dealers bought calls (positive gamma)**, rebalancing reduced daily RV in just 1 of 64 paired scenarios at baseline depth.

## Main results

**H1 is the principal hypothesis.** It asks whether rebalancing by call sellers raises daily RV more in a shallow market. The two auxiliary hypotheses ask whether this depth gap widens near expiration (H2) and whether hedging by call buyers reduces RV in a majority of pairs (H3). [Page 6 of the report][report-en] explains how this presentation relates to the [original design](../v5/docs/PROTOCOL.md).

The **hedging effect** is RV with rebalancing minus RV with the opening hedge held fixed. A positive value means higher volatility. Depth is measured relative to the baseline market (1×). All three tests use one-minute returns.

| Hypothesis | What we tested | Estimate | Decision |
| :--- | :--- | ---: | :--- |
| **H1&nbsp;·&nbsp;Depth** | Is the daily effect for call sellers larger at 0.5× depth than at 2× depth? | **+0.0621&nbsp;pp** | Supported |
| **H2&nbsp;·&nbsp;Close** | For call sellers, does the gap between 0.5× and 2× widen from the penultimate hour to the final hour? | **+0.0367&nbsp;pp** | Supported |
| **H3&nbsp;·&nbsp;Long&nbsp;γ** | For call buyers at 1× depth, does rebalancing reduce daily RV in more than half of the pairs? | **1 of 64** | Not&nbsp;supported |

*pp = percentage points of volatility. H2 compares the depth gap in the hedging effect at 15:00–16:00 with the same gap at 14:00–15:00, New York time. It does not rank the hours by volatility.*

[Study protocol](../v5/docs/PROTOCOL.md) · [Paired observations](../v5/results/replications.csv) · [Estimates at all five depths](../v5/results/sensitivity.csv) · [Test statistics, intervals and adjusted p-values](../v5/results/tests.json)

<details>
<summary><strong>What can change the result?</strong></summary>

A shallow market amplifies the price impact of any given order. Whether that order adds to volatility depends on its direction relative to the other orders in the auction.

- **Changing execution can reverse the depth effect.** In a separate 256-pair experiment, the H1 estimate moved from +0.0629 pp with full execution to −0.0197 pp with a price limit and a spread. A spread alone left the estimate unchanged. [Execution results](../comparison/hypothesis-checks/four-market-checks/03-execution/hypotheses.csv)
- **Changing the measurement interval can reverse the conclusion for call buyers.** At 1× depth with minute-by-minute hedging, daily RV fell in **6 of 256** pairs using one-minute returns and in **234 of the same 256** using five-minute returns. We averaged the five-minute RV estimates over all starting offsets. A price move and its reversal can cancel within a five-minute return. [Sampling results](../comparison/hypothesis-checks/h3-rv-report-check/hypotheses.csv)

These follow-up experiments use separate scenario sets. The original H3 decision applies to the 64 pairs and one-minute returns specified in the protocol.

</details>

## How the market works

The [v5 simulator](../v5/market.py) runs a single-price auction every minute. **40 fundamentalists** respond to public news and deviations from fundamental value, **20 chartists** follow recent trends, **20 clients** submit random stock orders and **20 dealers** hedge European calls that expire the same day (0DTE).

The strike equals the stock price at the open. A dealer with signed call exposure *n* targets **−nΔ** shares, where Δ measures how the call price responds to a change in the stock price. The dealer computes the Black–Scholes delta using the previous auction price, an updated variance estimate and the time left to expiry. After a price increase, call sellers generally buy shares to hedge, while call buyers sell. Those orders enter the next auction and can affect the next price.

| Design choice | Baseline v5 |
| :--- | :--- |
| Dealer position | ±650 units of the underlying across all 20 dealers |
| Market depth | 0.5×, 0.75×, 1×, 1.5× and 2× the baseline slope of fundamentalist demand |
| Paired design | 64 independent seeds × 5 depths × 2 position signs × 2 hedge rules |
| Trading time | Four 390-minute sessions per run. Discard the first and average the remaining three within each seed. |
| Volatility | RV (%) = 100 × √(Σ r²), where *r* is a log return within the selected window. No annualization. |
| Inference | One-sided paired t-tests for H1 and H2, an exact one-sided sign test for H3 and a Holm correction across all three at 5%. |

**Each independent observation corresponds to one random seed.** The 20 configurations within a seed share external shocks. Trading days and sampling offsets within a run also share a price history. The 1,280 rows in the baseline file therefore yield 64 independent observations per hypothesis.

<details>
<summary><strong>How well does v5 match SPY?</strong></summary>

We estimated the baseline return scale and intraday activity profile from SPY in July–September 2022. In a separate April–June 2023 comparison, absolute returns exceeded three within-day standard deviations in 1.14% of simulated minutes without options and 1.11% of SPY minutes. The model overstated average daily RV (0.934% versus 0.588%). Dealer positions and market depth are experimental inputs. These simulations cannot establish how much of SPY volatility real dealers caused. [Calibration](../comparison/SPY-market-data/news-response-calibration/README.md) · [Validation data](../comparison/SPY-market-data/news-response-calibration/results/validation.csv) · [Annual diagnostics](../comparison/SPY-market-data/course-validation/summary.csv)

</details>

<a name="как-воспроизвести-результаты"></a>

## Reproduce the results

Run the commands from the **repository root** with **Python 3.12**. The baseline uses [saved calibration inputs](../v5/data/) and checks their hashes in [settings.py](../v5/settings.py). Once the [Python dependencies](../v5/requirements.txt) are installed, the baseline and the checks below run offline.

### 1. Set up Python

On macOS or Linux, run the following commands.

```sh
python3.12 -m venv v5/.venv
source v5/.venv/bin/activate
python -m pip install -r v5/requirements.txt
```

<details>
<summary>Windows PowerShell setup</summary>

```powershell
py -3.12 -m venv v5/.venv
.\v5\.venv\Scripts\Activate.ps1
python -m pip install -r v5/requirements.txt
```

</details>

### 2. Verify the saved results

```sh
python -m unittest discover -s v5/tests -t v5
python comparison/SPY-market-data/course-validation/check_results.py
python comparison/hypothesis-checks/h123-position-size/verify.py
python comparison/dealer-hedging/fixed-count-rv/calculate.py --check
python comparison/dealer-hedging/fixed-count-rv/build.py --check
```

| Check | Expected result |
| :--- | :--- |
| [v5 unit tests](../v5/tests/) | 17 tests pass, including hedge direction, clearing and portfolio accounting. |
| [Market diagnostics](../comparison/SPY-market-data/course-validation/check_results.py) | Recomputes statistics for 252 and 2,305 sessions, the three baseline tests, six shock checks and five H1 position sizes. |
| [Position sensitivity](../comparison/hypothesis-checks/h123-position-size/verify.py) | Reconstructs 36 tests from 1,536 paired observations and checks 640 earlier H1 contrasts. |
| [Interactive table](../comparison/dealer-hedging/fixed-count-rv/) | Checks the dealer assignments, 1,920 fixed-count contrasts and all three tabs against the saved observations. |

#### Check the interactive figures

Run these from the repository root in the same v5 environment.

```sh
python report/explorer/build.py --check
python report/explorer/figures.py --check
```

The [builder](explorer/build.py) pairs the 1,280 rows of [replications.csv](../v5/results/replications.csv) by seed. It reconstructs the mean effects and 95% intervals for three windows at each depth and position sign. It also runs the v5 simulator for the first seed, 20261122, under all 20 configurations. The 60 retained sessions match that seed’s archived three-day means. The browser reconstructs each path from minute log returns rounded to eleven decimal places.

[Explore the result](https://lliukapoh.github.io/0dte-hedging-simulator/) or open `output/index.html` directly in a browser. For a different interface, edit the [HTML template](explorer/index.html.in). Running the same commands without `--check` rebuilds the standalone file and both README graphics in that order. Each graphic has a separate layout for screens up to 640 pixels wide. The cover uses day 3, short calls, 0.5× depth and the last hour. Both price indices equal 100 at the start of the session. The depth chart uses the [archived sensitivity estimates](../v5/results/sensitivity.csv) for Figure 1.

The site serves a copy of the contents of `output/` from the root of the `gh-pages` branch, with a `.nojekyll` file. The [original 40-depth table][latest] comes from its [separate builder](../comparison/dealer-hedging/fixed-count-rv/build.py). Its 256 scenarios are separate from the 64 in the baseline.

### 3. Rerun the baseline

```sh
python v5/experiment.py --output reproduction/v5
```

[experiment.py](../v5/experiment.py) runs the paired markets and [inference.py](../v5/inference.py) computes the tests. The command writes to `reproduction/v5/` and leaves the [published results](../v5/results/) intact. Compare `tests.json` with the [main results](#main-results) above. Use `replications.csv` to trace a single seed and `sensitivity.csv` to inspect each depth.

<details>
<summary>Reconstruct H1, H2 and H3 from one seed</summary>

Filter [replications.csv](../v5/results/replications.csv) to `seed = 20261122`. At each depth and gamma sign, subtract the `dynamic = 0` row from the `dynamic = 1` row. The file already averages over the three measured sessions.

| Test | Column and position | Contribution from this seed |
| :--- | :--- | :--- |
| H1 | `day`, short calls | 0.19481 − 0.01548 ≈ **+0.17933 pp** across 0.5× and 2× |
| H2 | `hour_change`, short calls | 0.07236 − (−0.00588) ≈ **+0.07824 pp** across the same depths |
| H3 | `day`, long calls at 1× | +0.10316 pp, so this pair contributes **zero** to the count of reductions |

For H1 and H2, average the 64 seed-level contrasts. For H3, count negative differences among nonzero pairs. There were no ties in the baseline.

</details>

### Which configurations enter the results?

Every released population panel has at least 100 agents. In the [population study](../comparison/hypothesis-checks/agent-population-behavior/), [current-price study](../comparison/hedge-frequency-and-rv/h3-current-auction-stress/) and [SPY recalibration](../comparison/hypothesis-checks/spy-recalibrated/), one smaller configuration belonged to the original test families. The [adjustment code](../comparison/hypothesis-checks/agent-population-behavior/holm_history.py) reconstructs its inputs in memory solely to preserve the original Holm correction. The public tables and paired data omit that configuration. The 10/50 mix has 10 fundamentalists, 50 chartists, 20 clients and 20 dealers.

## Report guide

Both full PDFs include the same [interactive table in Russian][latest]. Open the [live table](https://lliukapoh.github.io/0dte-hedging-simulator/H3-depth.html) to explore call buyers and sellers at 40 market depths, or choose a fixed mix of buyers and sellers at four depths. The [fixed-count study](../comparison/dealer-hedging/fixed-count-rv/) explains all three tabs. The mixed portfolios on page 43 use a separate [probability experiment][mixed].

Each PDF also includes 3,877 rows in 33 searchable statistical tables in the language of the report. If your viewer hides attachments, use the commands below to generate the two HTML supplements locally.

| Report pages | Question | Code and evidence |
| :--- | :--- | :--- |
| 3–12 | How do the model and baseline tests work? | [Model](../v5/README.md) · [Rules and hypotheses](../v5/docs/PROTOCOL.md) · [Results](../v5/results/tests.json) |
| 14–17 | How much of H1 follows from the auction rule? | [Identical order replay][replay] · [Intermediate depths][intermediate] · [Execution limits][execution] · [Liquidity withdrawal][liquidity] |
| 18–20 | Why does the effect change near expiry? | [Time to expiry][expiry] · [Strike dispersion][strikes] · [News seasonality][seasonality] · [Hour boundaries][boundaries] |
| 21–28 | When does long gamma stabilize prices? | [Delta timing][delta] · [Reversals][reversals] · [Sampling interval][sampling] · [Dealer schedules][schedules] · [Agent mix][agents] |
| 30–31 | Which conclusions survive the checks? | [Conclusions and references][report-en] · [Figure scripts](figures/code/) |
| 33–39 | How closely does the model match SPY? | [Course diagnostics][course] · [Pooled returns][daily] · [Minute data][minute] · [Holdout check][holdout] · [Recalibration][recalibration] |
| 40–45 | What changes across trading rules and portfolios? | [Depth and frequency][grid] · [Mixed dealer positions][mixed] · [Price paths][prices] · [Agent P&L][pnl] |
| 46–51 | Where are the additional statistical tests? | [Five sizes for H1][size5] · [Six sizes for H1–H3][size6] · [Market conditions][conditions] · [Paired checks][paired] |

Pages 47–48 report 36 position-size tests. Pages 49–50 report another 36 comparisons of RV sampling, delta timing, hour boundaries, news profiles, strikes and execution. The [experiment index](../comparison/README.md) links to the plans, scripts and paired data. The study notes are in English.

<details>
<summary>Scenario IDs and source tables</summary>

The ranges below are inclusive. Reusing a seed across configurations preserves pairing.

| Experiment | Seed range | Data |
| :--- | :--- | :--- |
| Baseline v5 | 20261122–20261185 | [64 scenarios](../v5/results/replications.csv) · [Five depths](../v5/results/sensitivity.csv) |
| Hedge schedules and RV sampling | 48000000–48000255 | [Grid][grid-summary] · [Pairs][grid-pairs] · [Direct comparisons][grid-direct] · [Two-cohort check][cohorts] |
| 64 paths of 252 sessions | 87000000–87000063 | [Daily statistics][daily-summary] · [By seed][by-seed] · [Lags 1–20][acf] · [Minute statistics][minute-summary] |
| News distribution and daily activity | Same 64 paths | [Controls][controls] · [Paired changes][changes] |
| Two alternative shock specifications | 113700000–113700063 | [Pairs][shock-pairs] · [Six tests][shock-tests] |
| Five position sizes for H1 | 113710000–113710127 | [640 observations][size5-pairs] · [Results][size5-summary] |
| Six position sizes for H1–H3 | A · 113710000–113710127<br>B · 113730000–113730127 | [Plan][size6-plan] · [1,536 observations][size6-pairs] · [36 tests][size6-summary] |
| 32 paths of 2,305 sessions | 113720000–113720031 | [Returns][long-paths] · [Course comparison][length] |

The six-size study fixes aggregate dealer exposure at 325, 487.5, 650, 812.5, 975 or 1,300 underlying units. Panel A reuses the earlier five sizes and adds 812.5. Panel B uses a new set of seeds. After the Holm correction over 36 tests, H1 and H2 each received support in all 12 settings. H3 received support in none.

</details>

<details>
<summary>Rerun the sensitivity experiments and SPY diagnostics</summary>

These scripts write into their study folders. Use a separate copy to preserve existing results. The [validation plan][course-plan] covers the comparisons with Lectures 11–12.

```sh
python comparison/hypothesis-checks/h1-position-size/run.py
python comparison/hypothesis-checks/h123-position-size/run.py
python comparison/hypothesis-checks/h123-position-size/verify.py
```

The repository includes [annual paths][annual] and [pooled statistics][pooled]. To regenerate them first, follow the [daily data instructions][daily]. Averaging kurtosis across 64 paths gives 4.26. Pooling all daily returns first gives 4.46.

```sh
python comparison/SPY-market-data/course-validation/run.py
python comparison/SPY-market-data/course-validation/summarize.py
python comparison/SPY-market-data/course-validation/intraday.py
python comparison/SPY-market-data/course-validation/length_check.py
python comparison/SPY-market-data/course-validation/check_results.py
```

`summarize.py` and `intraday.py` need the original SPY minute series. If the local cache is empty, the scripts download the data and verify the SHA-256 digest. [Data coverage][coverage] lists the sample dates and excluded sessions. The S&P 500 comparison uses [saved course statistics][course-data] by default. To use the original Seminar 11 file, pass `--stockdata /path/to/stockdata.csv` to `summarize.py`.

For related experiments, see [news response speed and amplitude][news], [hedge frequency versus sampling][frequency] and the [256-pair follow-up][sampling].

</details>

<details>
<summary>Regenerate the seven figures and supplementary tables</summary>

Run these commands from the root with the v5 environment active. The plots use saved results. The statistical supplement requires a C++17 compiler available as `c++` to reconstruct the original Holm adjustments.

```sh
python report/figures/code/english_assets.py
python report/supplementary_tests.py
```

The first command builds all seven English figures. The second generates `report/Tests-en.html` and `report/Tests-ru.html`. The [shared interactive table][latest] is already included. To regenerate it, run `python comparison/dealer-hedging/fixed-count-rv/build.py`. To regenerate the seven figures with Russian labels, run the four plot scripts directly.

```sh
python report/figures/code/figures.py
python report/figures/code/figures_validation.py
python report/figures/code/figures_robustness.py
python report/figures/code/figures_price.py
```

| Figures | What they show | Source |
| :--- | :--- | :--- |
| 1 and 2 | The hedging effect at five depths and the frequency of RV reductions | [figures.py](figures/code/figures.py) |
| 3 and 5 | Dealer synchronization and return autocorrelations | [figures_validation.py](figures/code/figures_validation.py) |
| 4 | The H1 daily contrast and the H2 change between the final two hours | [figures_robustness.py](figures/code/figures_robustness.py) |
| 6 and 7 | Price divergence and the effect of stopping hedge updates | [figures_price.py](figures/code/figures_price.py) |

</details>

<details>
<summary>Verify the printed tables or rebuild the full PDF</summary>

Use the current checkout with the v5 environment active. The two manuscript checks run directly on the saved results. The remaining commands generate figures, rebuild the shared interactive table and the two statistical supplements, and create the PDFs. The statistical supplement requires a C++17 compiler (`c++`). PDF generation requires Node.js, Playwright, pdf-lib and Chromium.

```sh
python report/printed_tests.py
python report/check_results.py
python comparison/dealer-hedging/fixed-count-rv/calculate.py --check
python comparison/dealer-hedging/fixed-count-rv/build.py
python report/figures/code/english_assets.py
python report/figures/code/figures.py
python report/figures/code/figures_validation.py
python report/figures/code/figures_robustness.py
python report/figures/code/figures_price.py
python report/supplementary_tests.py
npm install --no-save playwright pdf-lib
npx playwright install chromium
node report/build_pdf.cjs --english
node report/build_pdf.cjs --full
```

`printed_tests.py` verifies 36 follow-up comparisons in each language. `check_results.py` checks the baseline, market diagnostics, 36 position-size tests and 1,280 depth cells. The builder checks pagination, internal links, page overflow and the depth selector. To use an installed Chrome browser, set `CHROME_BIN` to its executable path.

[English source][source-en] · [Russian source][source-ru] · [English PDF][report-en] · [Russian PDF][pdf-ru] · [Shared table][latest]

</details>

## Model versions

| Version | What changed |
| :--- | :--- |
| [v2](../v2/support/stage.py) | Dealers keep the opening hedge fixed. The `v2-static` snapshot supplies the control. |
| [v3](../v3/README.md) | The `v3-study` experiment introduces dynamic delta hedging. |
| [v4-daily](../v4-daily/README.md) | Volatility varies across days. Minute-level news shocks remain Gaussian. |
| [v4](../v4/README.md) | Training data determine the distribution of minute-level news shocks. |
| [v5](../v5/README.md) | Prices respond faster to public news. The model repeats H1–H3 and compares results with frozen v4 estimates. |

Each version includes its own code, inputs and dependencies. Follow the instructions in the relevant version directory. To compare the saved releases, return to the repository root and run the following commands after step 3, which creates the output directory.

```sh
python comparison/compare.py v3/results v4-daily/results v4/results reproduction/contrasts.csv
python v5/support/compare_releases.py --output reproduction/v4-v5.csv
```

[Published v3 and v4 comparisons](../comparison/contrasts.csv) · [Paired v4 and v5 results](../v5/results/comparison.csv)

## Use of AI

The team defined the market rules, the order of events in each auction and the hypotheses. At each stage, team members gave [OpenAI Codex](https://openai.com/codex/) specific implementation tasks, ran the resulting code, compared its behavior with the formulas and refined the instructions while debugging. The team checked the paired observations and interpreted the results. Codex also assisted with figures, drafting, translation and the [interactive replay](explorer/index.html.in).

For this English edition, a local [Argos Translate](https://www.argosopentech.com/) model produced an initial translation of the study notes. Codex assisted with editing. The Russian report uses the labels in `report/Report.ru.json`.

Page 10 of the report describes the original development process. The source files credit Codex where used. The [market engine](../v5/market.py), [parameter loader](../v5/settings.py) and [depth explorer generator](../comparison/dealer-hedging/fixed-count-rv/build.py) retain their attribution. The parameter loader validates the saved calibration files by SHA-256. The [tests](../v5/tests/) check hedge direction, execution order and portfolio accounting.

[mini]: ../output/pdf/%D0%9C%D0%B8%D0%BD%D0%B8-%D0%BE%D1%82%D1%87%D1%91%D1%82%200DTE.pdf
[latest]: ../output/H3-depth.html
[report-en]: ../output/pdf/0DTE%20Hedging%20Report.pdf
[source-en]: Report.html
[source-ru]: %D0%9E%D1%82%D1%87%D1%91%D1%82.html
[pdf-ru]: ../output/pdf/%D0%9E%D1%82%D1%87%D1%91%D1%82%20%E2%80%94%20%D1%85%D0%B5%D0%B4%D0%B6%D0%B8%D1%80%D0%BE%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5%20%D0%BE%D0%BF%D1%86%D0%B8%D0%BE%D0%BD%D0%BE%D0%B2%200DTE.pdf
[replay]: ../comparison/hypothesis-checks/six-defense-checks/01-replay/README.md
[intermediate]: ../comparison/hypothesis-checks/six-defense-checks/01-replay/intermediate-depths/README.md
[execution]: ../comparison/hypothesis-checks/four-market-checks/03-execution/README.md
[liquidity]: ../comparison/hypothesis-checks/four-market-checks/01-depth/README.md
[expiry]: ../comparison/hypothesis-checks/h2-expiry-clock/README.md
[strikes]: ../comparison/hypothesis-checks/four-market-checks/02-strikes/README.md
[seasonality]: ../comparison/hypothesis-checks/h2-news-seasonality/README.md
[boundaries]: ../comparison/hypothesis-checks/h2-hour-boundaries/README.md
[sampling]: ../comparison/hypothesis-checks/h3-rv-report-check/README.md
[agents]: ../comparison/hypothesis-checks/agent-population-behavior/README.md
[recalibration]: ../comparison/hypothesis-checks/spy-recalibrated/README.md
[conditions]: ../comparison/hypothesis-checks/four-market-checks/README.md
[paired]: ../comparison/hypothesis-checks/six-defense-checks/README.md
[size5]: ../comparison/hypothesis-checks/h1-position-size/README.md
[size6]: ../comparison/hypothesis-checks/h123-position-size/README.md
[delta]: ../comparison/hedge-frequency-and-rv/h3-current-auction/README.md
[reversals]: ../comparison/hedge-frequency-and-rv/h3-reversal-contribution/README.md
[schedules]: ../comparison/hedge-frequency-and-rv/h3-current-schedule-phases/README.md
[grid]: ../comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/README.md
[cohorts]: ../comparison/hedge-frequency-and-rv/h3-phase-cohort-check/README.md
[frequency]: ../comparison/hedge-frequency-and-rv/h3-rv-sampling/README.md
[mixed]: ../comparison/dealer-hedging/mixed-dealer-gamma/README.md
[prices]: ../comparison/dealer-hedging/h3-price-paths/README.md
[pnl]: ../comparison/dealer-hedging/agent-pnl/README.md
[course]: ../comparison/SPY-market-data/course-validation/README.md
[daily]: ../comparison/SPY-market-data/daily-stylized-facts/README.md
[minute]: ../comparison/SPY-market-data/minute-moment-calibration/README.md
[holdout]: ../comparison/SPY-market-data/intraday-holdout-check/README.md
[news]: ../comparison/depth-and-news/h3-factorial/README.md
[grid-summary]: ../comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/summary.csv
[grid-pairs]: ../comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/pairs.csv
[grid-direct]: ../comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/direct.csv
[daily-summary]: ../comparison/SPY-market-data/course-validation/summary.csv
[by-seed]: ../comparison/SPY-market-data/course-validation/by_seed.csv
[acf]: ../comparison/SPY-market-data/course-validation/autocorrelation.csv
[minute-summary]: ../comparison/SPY-market-data/course-validation/minute_summary.csv
[controls]: ../comparison/SPY-market-data/course-validation/controls.npz
[changes]: ../comparison/SPY-market-data/course-validation/paired_changes.csv
[shock-pairs]: ../comparison/SPY-market-data/course-validation/hedge_pairs.csv
[shock-tests]: ../comparison/SPY-market-data/course-validation/hedge_tests.json
[long-paths]: ../comparison/SPY-market-data/course-validation/long_paths.npz
[length]: ../comparison/SPY-market-data/course-validation/length_summary.csv
[coverage]: ../comparison/SPY-market-data/course-validation/coverage.json
[course-data]: ../comparison/SPY-market-data/course-validation/course_reference.json
[course-plan]: ../comparison/SPY-market-data/course-validation/PLAN.md
[size5-pairs]: ../comparison/hypothesis-checks/h1-position-size/pairs.csv
[size5-summary]: ../comparison/hypothesis-checks/h1-position-size/summary.csv
[size6-pairs]: ../comparison/hypothesis-checks/h123-position-size/pairs.csv
[size6-summary]: ../comparison/hypothesis-checks/h123-position-size/summary.csv
[size6-plan]: ../comparison/hypothesis-checks/h123-position-size/PLAN.md
[annual]: ../comparison/SPY-market-data/daily-stylized-facts/daily.npz
[pooled]: ../comparison/SPY-market-data/daily-stylized-facts/summary.csv
