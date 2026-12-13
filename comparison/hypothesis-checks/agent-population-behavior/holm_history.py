"""Reconstruct the original Holm families without publishing small-market outputs.

Implementation prepared with OpenAI Codex (https://openai.com/codex/).
The excluded configuration is used only to recover the original step-down
ordering. Never use its estimates in the reported comparisons.
"""
from functools import lru_cache
import sys

import numpy as np
from scipy.stats import binomtest, ttest_1samp

from population_study import DEBUG_CONFIG, DIAGNOSTIC, HERE, SEEDS, STEPS, block, mean_session_rv

COMP = HERE.parents[1]
sys.path.extend([str(COMP / "hedge-frequency-and-rv/h3-current-auction-stress"),
                 str(COMP / "hypothesis-checks/spy-recalibrated")])


@lru_cache(None)
def population_rows():
    import pandas as pd
    rows = [row for start in range(0, len(SEEDS), 64)
            for row in block((DIAGNOSTIC, start), config=DEBUG_CONFIG)]
    return pd.DataFrame(rows, columns="scenario seed gamma depth step window fixed active".split())


@lru_cache(None)
def current_effects():
    from engine import batch
    def measure(h, mode):
        path = batch(SEEDS, DEBUG_CONFIG, 1., h, 650, mode)
        return np.stack([np.mean([mean_session_rv(path, k, q, "full")
                                  for q in range(k)], axis=0) for k in STEPS])
    fixed = measure(1, "fixed")
    return {(h, mode): measure(h, mode) - fixed
            for h in STEPS for mode in ("lag", "current")}


@lru_cache(None)
def calibration_panel(label):
    # Load by path because several experiments have a script named run.py.
    from importlib.util import module_from_spec, spec_from_file_location
    from paths import BASE, Q2, tapes
    spec = spec_from_file_location("calibration_run", HERE.parent / "spy-recalibrated/run.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    params = {"v5": BASE, "q2": Q2}[label]
    return module.primary(tapes(params, tuple(SEEDS)), params, DIAGNOSTIC,
                          config=DEBUG_CONFIG)


def one_sided(x):
    n = np.count_nonzero(x)
    return binomtest(int((x < 0).sum()), n, alternative="greater").pvalue if n else 1.


@lru_cache(None)
def supplement_inputs(family):
    """Supply only the omitted raw probabilities for the report's Holm check."""
    if family == "current":
        data = current_effects()
        return [one_sided(x) for h in STEPS for x in data[h, "current"]]
    if family in ("v5", "q2"):
        panel = calibration_panel(family)
        e = panel[:, :, :, 1] - panel[:, :, :, 0]
        steps = range(len(STEPS))
    else:
        assert family in ("minute", "longer")
        rows = population_rows()
        market = [(-1, .5), (-1, 2.), (1, 1.)]
        e = np.empty((3, len(STEPS), 3, len(SEEDS)))
        for (g, d, k, w), t in rows.groupby(["gamma", "depth", "step", "window"]):
            t = t.sort_values("seed")
            np.testing.assert_array_equal(t.seed, SEEDS)
            e[market.index((g, d)), STEPS.index(k), ("day", "previous", "last").index(w)] = t.active - t.fixed
        steps = [0] if family == "minute" else range(1, len(STEPS))
    diff = e[0] - e[1]
    probs = []
    for k in steps:
        for x in (diff[k, 0], diff[k, 2] - diff[k, 1]):
            probs.append(ttest_1samp(x, 0, alternative="greater").pvalue)
        probs.append(one_sided(e[2, k, 0]))
    return probs
