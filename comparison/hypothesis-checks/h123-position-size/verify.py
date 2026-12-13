"""Recalculate the extension from its CSVs without loading the simulator.

Prepared with OpenAI Codex (https://openai.com/codex/).
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.special import betaincinv


HERE = Path(__file__).resolve().parent


def records(filename):
    with (HERE / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=1e-10, atol=1e-13)


def probability(a, b):
    np.testing.assert_allclose(a, float(b), rtol=1e-9, atol=0)


def main():
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    raw = records("pairs.csv")
    tests = records("summary.csv")
    sizes = (325., 487.5, 650., 812.5, 975., 1300.)
    panels = {"A": 113710000, "B": 113730000}
    legacy = {(int(r["seed"]), -float(r["signed_units"])): r
              for r in records("../h1-position-size/pairs.csv")}
    assert len(raw) == 1536 and len(tests) == 36 and len(legacy) == 640
    assert {(r["panel"], float(r["units_abs"]), r["hypothesis"]) for r in tests} == {
        (pid, size, h) for pid in panels for size in sizes for h in ("H1", "H2", "H3")}
    assert {(r["panel"], float(r["units_abs"]), int(r["seed"])) for r in raw} == {
        (pid, size, s) for pid, start in panels.items() for size in sizes
        for s in range(start, start+128)}
    pvalues = []
    for test in tests:
        pid, size, h = test["panel"], float(test["units_abs"]), test["hypothesis"]
        assert float(test["signed_units"]) == (size if h == "H3" else -size)
        assert float(test["scale"]) == size / 650.
        group = sorted([r for r in raw if r["panel"] == pid and float(r["units_abs"]) == size],
                       key=lambda r: int(r["seed"]))

        def col(k):
            return np.array([float(r[k]) for r in group])

        def contrast(w):
            return ((col("thin_active_"+w)-col("deep_active_"+w))
                    -(col("thin_fixed_"+w)-col("deep_fixed_"+w)))

        if h == "H1":
            x = contrast("day")
            if pid == "A" and size != 812.5:
                old = [legacy.pop((int(r["seed"]), size)) for r in group]
                close(x, [float(r["H1"]) for r in old])
                for field in ("thin_fixed", "thin_active", "deep_fixed", "deep_active"):
                    close(col(field+"_day"), [float(r[field]) for r in old])
        elif h == "H2":
            x = contrast("last") - contrast("previous")
        else:
            x = col("long_active_day") - col("long_fixed_day")
        close(x, col("H3_delta" if h == "H3" else h))
        close([np.mean(x), np.median(x)], [float(test[k]) for k in ("mean_delta_pp", "median_delta_pp")])
        if h == "H3":
            k, n = int((x < 0).sum()), int((x != 0).sum())
            assert int(test["ties"]) == len(x)-n
            effect, statistic = k/n, k
            lo = 0. if k == 0 else betaincinv(k, n-k+1, .025)
            hi = 1. if k == n else betaincinv(k+1, n-k, .975)
            p = stats.binom.sf(k-1, n, .5)
        else:
            n = len(x)
            assert int(test["df"]) == n-1 and int(test["ties"]) == 0
            effect, se = np.mean(x), np.std(x, ddof=1) / np.sqrt(n)
            lo, hi = stats.t.interval(.95, n-1, loc=effect, scale=se)
            statistic = effect / se
            p = stats.t.sf(statistic, n-1)
            loo = [np.delete(x, i).mean() for i in range(n)]
            close([min(loo), max(loo)], [float(test[k]) for k in ("loo_min", "loo_max")])
            draws = np.random.default_rng(107).integers(n, size=(10000, n))
            close(np.percentile(x[draws].mean(axis=1), [2.5, 97.5]),
                  [float(test[k]) for k in ("boot_low", "boot_high")])
        assert n == int(test["n"])
        close([effect, lo, hi, statistic],
              [float(test[k]) for k in ("estimate", "ci_low", "ci_high", "statistic")])
        probability(p, test["p"])
        pvalues.append(p)
    assert not legacy
    for t, p in zip(tests, pvalues, strict=True):
        # Equivalent Holm calculation using distinct thresholds, including tied p-values.
        adjusted = min(1., max(q*sum(z >= q for z in pvalues) for q in pvalues if q <= p))
        probability(adjusted, t["p_holm"])
        assert (adjusted < .05) == (t["reject"] == "True")
    print("OK: 1,536 paired rows, 640 earlier H1 contrasts, 36 tests, intervals and Holm decisions.")


if __name__ == "__main__":
    main()
