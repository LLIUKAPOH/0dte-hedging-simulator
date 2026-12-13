# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Changes in current-price H3 relative to the original baseline population."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import binomtest, t

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "hypothesis-checks/agent-population-behavior"))
from population_study import SCENARIOS
from inference import holm
from holm_history import current_effects, DIAGNOSTIC, STEPS


def main():
    frames = []
    for chunk in pd.read_csv(HERE / "pairs.csv.gz", chunksize=32_768, float_precision="round_trip"):
        selected = chunk.query(
            'clock == "phase_mean" and window == "day" and depth == 1 and units == 650 and hedge == 1'
        )
        frames.append(selected.loc[selected.scenario.isin(SCENARIOS), ["scenario", "seed", "rv_minutes", "fixed", "current"]])
    data = pd.concat(frames)
    data["effect"] = data.current - data.fixed
    panel = data.pivot(index=["rv_minutes", "seed"], columns="scenario", values="effect")
    assert panel.shape == (4 * 256, 18) and not panel.isna().any().any()
    panel[DIAGNOSTIC] = pd.Series(current_effects()[1, "current"].ravel(),
        index=pd.MultiIndex.from_product([STEPS, range(48_000_000, 48_000_256)], names=panel.index.names))
    rows = []
    for step, group in panel.groupby(level="rv_minutes"):
        base = group["base"]
        for scenario in (*SCENARIOS, DIAGNOSTIC):
            if scenario == "base":
                continue
            variant = group[scenario]
            gained = int(((variant < 0) & (base >= 0)).sum())
            lost = int(((variant >= 0) & (base < 0)).sum())
            discordant = gained + lost
            p = binomtest(gained, discordant).pvalue if discordant else 1.0
            difference = variant - base
            mean = difference.mean()
            margin = t.ppf(0.975, len(variant) - 1) * difference.std(ddof=1) / np.sqrt(len(variant))
            rows.append(dict(scenario=scenario, rv_minutes=step, n=len(base),
                             base_lower=int((base < 0).sum()), variant_lower=int((variant < 0).sum()),
                             gained=gained, lost=lost, mean_effect_change_pp=mean,
                             mean_low_pp=mean - margin, mean_high_pp=mean + margin, p=p))
    result = pd.DataFrame(rows)
    assert len(result) == 72
    result["p_holm"] = holm(result.p)
    result = result[result.scenario != DIAGNOSTIC]
    assert len(result) == 68
    result.to_csv(HERE / "population_contrasts.csv", index=False)


if __name__ == "__main__":
    main()
