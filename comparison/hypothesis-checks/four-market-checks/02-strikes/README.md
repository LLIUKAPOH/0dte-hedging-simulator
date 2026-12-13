# One expiry and several strikes

**The main result.** In base v5, the allocation of the same 650 option units between five strikes reduced the minute contrast of H2 from +0.03793 to +0.00269 pp hourly RV (by about 93%). The “five strike minus one” pair difference was −0.03524 pp 256 independent scenarios, individual 95% Dee −0.04150 before −0.02898; bilateral p until the general amendment 1.46 × 10⁻²³. The direction H2 remained, the value was less than the operating reference point 0.01 pp. H2 measures the increase in hedge exposure in the last hour relative to the previous one at a depth of 0.5× minus the same gain by 2×.

| Portfolio call | Units | Initial gamma, a fraction of a gamma one strike at 650 units | H1, minute RV, pp | H2, minute RV, pp | H3, number of decreases on steps RV 1/3/5/15, of 256 |
|---|---:|---:|---:|---:|---|
| One strike at the opening price | 650 | 1,000 | +0,06288 | +0,03793 | 2 / 234 / 235 / 220 |
| Three, −0.5 to +0.5 Day Sigma | 650 | 0,922 | +0,03007 | +0,00709 | 6 / 256 / 256 / 256 |
| Five, −1 to +1 Day Sigma | 650 | 0,796 | +0,01695 | +0,00269 | 12 / 256 / 256 / 256 |
| Same five, aligning the initial gamma | 817 on average | 1,000 | +0,02973 | +0,00396 | 3 / 256 / 256 / 256 |

In the small market (0.5×), the gain to the minute RV from hedge for one strike was +0.02932 pp in the penultimate hour and +0.06901 in the last. For five strikes - +0.00966 and +0.01249. When aligning the initial gamma H2 remains less than the original at 0.03397 pp (95% CI difference from −0.04017 to −0.02777). This opening alignment is not enough to reproduce the original gain to expiry. Initial delta, portfolio value and subsequent intraday gamma did not align.

H1 and H2 confirmed on all four RV steps across all four portfolios after Holm's correction on 12 tests of each portfolio. For H3, most of the declines were confirmed at steps 3, 5 and 15 minutes. In the five strike mode, when measured through 15 minutes down 0.01 pp gave only 42 of 256 steam. The modes are tested on simulated single-sign portfolios with synchronous minute-by-minute updates at the past price. The number of options and the width of the strike are scripted here.

## How the comparison works

At the opening of each day, strikes are set relative to the current spot in units of forecast daily sigma from the known EWMA at the opening. During the day, all calls have the same expiry date and fixed execution prices. High and low strikes give different deltas at the same spot. The sum of the delta with the contract weights determines the bid in the shares. The same tape of initial shocks runs through each mode, 256 independent seed, the first day of the warm-up, the other three days and all phases of the RV averaging within the seed. In a fixed mode, the initial hedge is issued outside the auction, and in the day is not traded. Therefore, the price of a fixed branch is the same for all portfolios at a given depth. The basic single-strike mode is matched to individual v5 agents on four seed for all three depth and sign combinations, in both branches. Maximum absolute difference of minute log-incomes 2.98 × 10⁻¹⁴.

From the root of the project run `.venv/bin/python comparison/hypothesis-checks/four-market-checks/02-strikes/run_strikes.py`.

- [Plan before calculation](PLAN.md), [code](run_strikes.py) and [v5 reconciliation](audit.json).
- [Paired RVs as a percentage for each seed and each window](pairs.csv.gz), [Opening dimensions and gamma averaged over three days of active mode](opening_books.csv.gz).
- [Estimates and intervals H1–H3](summary.csv), [direct pairing differences and corrections](direct.csv). For H3 `estimate` and `change` the share and change of the share of reductions, `mean_pp` Average RV difference or change. The basic p of five strikes is part of the family of the lead experiment; a separate correction is applied for 35 auxiliary pair comparisons.
