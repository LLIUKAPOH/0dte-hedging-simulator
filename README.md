<a href="https://lliukapoh.github.io/0dte-hedging-simulator/?lang=en&amp;mode=replay&amp;side=sell&amp;depth=0.5&amp;day=3&amp;zoom=close">
  <picture>
    <source media="(max-width: 640px) and (prefers-reduced-motion: reduce)" srcset="report/explorer/session-mobile.svg#still">
    <source media="(max-width: 640px)" srcset="report/explorer/session-mobile.svg">
    <source media="(prefers-reduced-motion: reduce)" srcset="report/explorer/session.svg#still">
    <img src="report/explorer/session.svg" alt="Replay the final hour of a simulated day. At half depth, the market with minute-by-minute hedging swings more sharply near the close than the market with a fixed opening hedge.">
  </picture>
</a>

# Does hedging amplify volatility?

[**Explore the model**](https://lliukapoh.github.io/0dte-hedging-simulator/?lang=en) · [Демо на русском](https://lliukapoh.github.io/0dte-hedging-simulator/?lang=ru) · [Report (EN)](https://lliukapoh.github.io/0dte-hedging-simulator/pdf/0DTE%20Hedging%20Report.pdf) · [Отчёт (RU)](https://lliukapoh.github.io/0dte-hedging-simulator/pdf/Отчёт%20—%20хеджирование%20опционов%200DTE.pdf) · [Кратко (RU)](https://lliukapoh.github.io/0dte-hedging-simulator/pdf/Мини-отчёт%200DTE.pdf)

**For call sellers, the increase in volatility from rebalancing was 8.6 times as large in a shallow market as in a deep one.** In our simulation, dealers sold calls expiring that day (0DTE). They typically bought shares after a price rise to hedge their exposure. Those orders moved the price more when market depth was low.

We ran each scenario twice with identical news and client orders. In one market, dealers rebalanced every minute. In the other, they kept their opening hedge. We measured daily realized volatility (RV) from one-minute returns. Rebalancing added **0.07022 percentage points (pp)** on average at half the baseline depth and **0.00815 pp** at double depth.

## Try the experiment

1. [Change market depth](https://lliukapoh.github.io/0dte-hedging-simulator/?lang=en&depth=0.5). Move from 0.5× to 2× and watch the gap between the two markets narrow. Each point averages 64 paired scenarios.
2. [Replay the final hour](https://lliukapoh.github.io/0dte-hedging-simulator/?lang=en&mode=replay&depth=0.5&day=3&zoom=close). Press **Play**, then switch from **Price** to **Running RV**. The cover shows this one session. The prices finish just 0.034 index points apart, yet one path fluctuates much more.
3. [Switch to call buyers](https://lliukapoh.github.io/0dte-hedging-simulator/?lang=en&side=buy&depth=1). A call buyer typically sells shares after a price rise. If the price is already reversing at the next auction, that sale can deepen the fall.

## Main results

<picture>
  <source media="(max-width: 640px) and (prefers-reduced-motion: reduce)" srcset="report/explorer/market-depth-mobile.svg#still">
  <source media="(max-width: 640px)" srcset="report/explorer/market-depth-mobile.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="report/explorer/market-depth.svg#still">
  <img src="report/explorer/market-depth.svg" alt="For call sellers, the mean effect of rebalancing on hourly realized volatility is larger in the final hour at all five depths. The gap narrows as market depth increases.">
</picture>

**At 0.5× depth, rebalancing had 2.24 times the effect on volatility in the final hour** (+0.0691 pp) as in the preceding hour (+0.0309 pp). At 2× depth, the gap between hours shrank to 0.0015 pp.

*Each point shows hourly RV with minute-by-minute rebalancing minus hourly RV with a fixed hedge for call sellers. Blue circles show 14:00–15:00 and orange squares show 15:00–16:00, New York time. Each depth uses 64 paired scenarios. Bars show individual 95% confidence intervals.* [Figure data](v5/results/sensitivity.csv)

| Question | Result |
|:---|---:|
| **H1** · How much larger was the daily RV effect at 0.5× than at 2×? | **+0.0621 pp** |
| **H2** · How much wider was the 0.5× versus 2× gap in the final hour than in the preceding hour? | **+0.0367 pp** |
| **H3** · At 1×, how often did daily RV fall for call buyers? | **1 of 64** |

The data support H1, the main hypothesis, and H2 after Holm correction at 5%. H3 predicted a reduction in most pairs. We found no evidence for it. [Statistical tests](v5/results/tests.json) · [Protocol](v5/docs/PROTOCOL.md) · [Paired observations](v5/results/replications.csv)

### What changes the conclusion?

The baseline fills every hedge order in the next auction and measures RV from one-minute returns. Two follow-up experiments show why those choices matter.

- **Execution.** In a separate 256-pair experiment, adding a price limit and a spread [reversed the depth effect](comparison/hypothesis-checks/four-market-checks/03-execution/README.md).
- **Measurement.** For call buyers at 1×, RV fell in 6 of 256 pairs with one-minute returns and 234 of the same 256 with five-minute returns. [Why sampling matters](comparison/hypothesis-checks/h3-rv-report-check/README.md)

[**Explore all 40 depths in the original tables (RU)**](https://lliukapoh.github.io/0dte-hedging-simulator/H3-depth.html) · [Study design](comparison/dealer-hedging/fixed-count-rv/README.md)

<a name="как-воспроизвести-результаты"></a>
<a name="reproduce-the-results"></a>

## Run the simulator

Use Python 3.12 from the repository root. The v5 model runs offline after installation.

```sh
python3.12 -m venv v5/.venv
source v5/.venv/bin/activate
python -m pip install -r v5/requirements.txt
python -m unittest discover -s v5/tests -t v5
python v5/experiment.py --output reproduction/v5
```

Compare `reproduction/v5/tests.json` with the [published results](v5/results/tests.json). Each of 64 seeds covers five depths, two dealer positions and two hedge rules. The simulator discards the first session and averages the next three.

[Windows setup and verification](report/GUIDE.md#reproduce-the-results) · [Rebuild the demo](report/GUIDE.md#check-the-interactive-figures) · [Market engine](v5/market.py)

## About the study

[**The Impact of Short-Dated Option Hedging on the Stability of an Agent-Based Market**](output/pdf/0DTE%20Hedging%20Report.pdf)

Kondratev Makar · Charikov Nikita · Velikih Igor<br>
HSE University · Faculty of Computer Science · Financial Mathematics · December 2026

SPY data inform the calibration. Dealer positions and market depth are experimental inputs. The [validation checks](report/GUIDE.md#how-the-market-works) document where the model differs from SPY. The simulations cannot establish how much dealer hedging contributed to actual SPY volatility.

[Report guide](report/GUIDE.md#report-guide) · [Experiment index](comparison/README.md) · [Model versions](report/GUIDE.md#model-versions) · [Use of AI](report/GUIDE.md#use-of-ai)

## License

The project’s original code is available under the [MIT License](LICENSE). [KaTeX](report/math/LICENSE.txt) retains its own license. The MIT grant excludes market data and research reports.
