# Search for ready implementations, 22.11.2026

The review complements the literary review in [SOURCES.md](SOURCES.md). Suitability Criterion: Dealer transactions must change the price of the underlying asset, and the last hour effect must result from the transactions. The engine must maintain the same external shocks in the control and experiment. The purpose of search is to find close solutions, not to prove the absence of a specific implementation in all public or private repositories.

## Looking for

Used public GitHub API `GET /search/repositories` (Search repositories from metadata, not search all source files). To reproduce, transfer one of the lines as a parameter `q`The number of results may change.

| Request | Found |
|---|---:|
| `"gamma squeeze" simulation` | 1 |
| `"0DTE" "gamma" simulation` | 1 |
| `"delta hedging" "agent based"` | 0 |
| `"gamma positioning" Buis` | 0 |
| `"gamma squeeze" "order book"` | 0 |
| `"dealer hedging" simulator` | 0 |
| `"option hedging" "artificial market"` | 0 |
| `"gamma squeeze" agent-based` | 0 |
| `"gamma squeeze" simulator` | 0 |

Additionally, they searched the Internet for the Buis article with the keys “replication data software” and for Kawakubo and Buis with the keys “simulator code”. The search led to [work of Buis and co-authors](https://doi.org/10.1016/j.jedc.2024.104880) and [Kawakubo and co-authors](https://doi.org/10.20965/jaciii.2014.p0558). The public repository of the replication of these works on these requests has not been confirmed. It's a limited search, not a proof of lack of material.

## Two close implementations

1. **gamma-exposure-0dte-agent-based-simulation**. This demonstration already has a gamma sign hedging flow, impulse and noise bids, intraday horizon and spot price change. Verification of the reference `simulationService.ts` It revealed an important difference: in the last 20% of the trajectory, hedging flows are specially strengthened, and in the squeeze regime specified by the authors, the impact of the bid on the price is doubled. Using these rules for our question would, in part, predetermine the answer. Checks also work with minutes of one run. There is no license file in the verified version, and the GitHub API does not specify the project license. The source was not transferred. [Fixed version, calculation of flows and prices](https://github.com/oolgamakogonova-debug/gamma-exposure-0dte-agent-based-simulation/blob/18b6e0e6e5f07fd57827ac57fd5ff90878f25f13/services/simulationService.ts#L213-L280)
2. **TheGreeksOptionAnalysis** (MIT). In the Gamma Squeeze Jupyter Notepad section, the author compares two trajectories with a common flux of random numbers. This is a suitable principle of pair comparison. However, the price is based on GBM with a predetermined positive addition to drift when the price is above the initial threshold; the liquidity and clearing coming from counterparties are not modeled. This is a training illustration of the mechanism. We kept the principle of comparability of shocks and implemented our own auction. The code wasn't copied. [Notepad in the verified version](https://github.com/JRodriguezToledo/TheGreeksOptionAnalysis/blob/c2e90ba592b84b2e3218261e66723f41433f4448/TheGreeksJRT.ipynb) · [License for this version](https://github.com/JRodriguezToledo/TheGreeksOptionAnalysis/blob/c2e90ba592b84b2e3218261e66723f41433f4448/LICENSE)

In our experiment, the expiry approximation acts through the residual time in the delta and the execution of a new bid at the same auction as used in the previous hour. So the last hour may not show any more effect.
