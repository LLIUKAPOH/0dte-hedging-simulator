"""Duration check for the sample size in Lecture 11 Notes, Table 7.

Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""
import json

import numpy as np

from run import HERE, market, simulate
from summarize import facts, save_csv

SEEDS = list(range(113_720_000, 113_720_032))
LENGTH = 2305
CHUNK = 4


def run():
    if sum(market.AGENTS.values()) != 100 or market.DAYS != 4 or market.MINUTES != 390:
        raise ValueError("Expected baseline v5")
    paths = []
    for start in range(0, len(SEEDS), CHUNK):
        seeds = SEEDS[start:start+CHUNK]
        short = simulate(seeds, "v5")["returns"]
        before = market.DAYS
        try:
            market.DAYS = LENGTH + 1
            result = simulate(seeds, "v5")
        finally:
            market.DAYS = before
        r = result["returns"]
        np.testing.assert_allclose(r[:, :3], short, atol=1e-12, rtol=0)
        assert r.shape == (len(seeds), LENGTH, 390) and not np.any(result["hedge_flow"])
        paths.append(r.sum(axis=2))
        del r, result
        print(f"Checked {start+len(seeds)}/{len(SEEDS)} paths of {LENGTH} sessions", flush=True)
    daily = np.concatenate(paths)
    assert daily.shape == (len(SEEDS), LENGTH)
    np.savez_compressed(HERE / "long_paths.npz", daily=daily, seeds=SEEDS)
    return daily


def summarize(daily):
    course = json.loads((HERE / "course_reference.json").read_text())
    assert course["returns"] == LENGTH
    observed = course["facts"]
    sigma = observed["annual_vol_pct"] / 100 / np.sqrt(252)
    normal = sigma*np.random.default_rng(113720).standard_normal(daily.shape)
    estimates, summaries = [], []
    for name, panel in [("first_252", daily[:, :252]), ("full_2305", daily), ("gaussian_2305", normal)]:
        scores = [facts(path) for path in panel]
        if name != "gaussian_2305":
            estimates.extend(dict(variant=name, seed=seed, **row) for seed, row in zip(SEEDS, scores))
        for metric in scores[0]:
            x = [row[metric] for row in scores]
            summaries.append(dict(variant=name, metric=metric, n=len(x),
                                  mean=np.mean(x), sd=np.std(x, ddof=1)))
    for key, value in observed.items():
        summaries.append(dict(variant="GSPC", metric=key, n=1, mean=value, sd=""))
    save_csv("length_by_seed.csv", estimates)
    save_csv("length_summary.csv", summaries)


if __name__ == "__main__":
    summarize(run())
