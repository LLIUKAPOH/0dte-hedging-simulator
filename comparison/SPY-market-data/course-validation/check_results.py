"""Independent offline check of the saved v5 series and paired experiments.

Run from the repository root with Python 3.12 and v5/requirements.txt:
python comparison/SPY-market-data/course-validation/check_results.py

Prepared with OpenAI Codex (https://openai.com/codex/).
"""
import csv
import json
from pathlib import Path

import numpy as np
from scipy import stats

COURSE = Path(__file__).resolve().parent
ROOT = COURSE.parents[2]
SIZE = ROOT / "comparison/hypothesis-checks/h1-position-size"
V5 = ROOT / "v5/results"
DAY = ["annual_vol_pct", "kurtosis", "acf_r_1", "acf_abs_1", "acf_abs_5", "acf_abs_20", "leverage"]


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def estimate(r):
    """Independent computation from an array of paths. Rows never meet at a lag."""
    def lag(a, b, k):
        return stats.pearsonr(a[:, :-k], b[:, k:], axis=1).statistic
    absolute = np.abs(r)
    values = [100*np.std(r, axis=1)*np.sqrt(252),
              stats.kurtosis(r, axis=1, fisher=False, bias=True), lag(r, r, 1),
              *(lag(absolute, absolute, k) for k in (1, 5, 20)), lag(r, absolute, 1)]
    return dict(zip(DAY, values))


def close(a, b):
    np.testing.assert_allclose(a, b, atol=1e-13, rtol=1e-10)


def check_paths():
    """Rebuild daily, monthly and volume diagnostics before looking at the tables."""
    with np.load(COURSE / "controls.npz") as data:
        panels = dict(zip(data["variants"].tolist(), data["paths"], strict=True))
        seeds = data["seeds"]
        minute_k = dict(zip(panels, data["minute_k"], strict=True))
        assert len(panels) == 5 and len(set(seeds)) == 64
    with np.load(COURSE.parent / "daily-stylized-facts/daily.npz") as data:
        np.testing.assert_array_equal(seeds, data["seeds"])
        close(panels["v5"], data["paths"][0])
        panels["short"], panels["long"] = data["paths"][1:]
    pooled = json.loads((COURSE / "pooled.json").read_text())
    records = {(v["variant"], int(v["seed"])): v for v in read(COURSE / "by_seed.csv")}
    acfs = {(v["metric"], int(v["lag"])): v for v in read(COURSE / "autocorrelation.csv")
            if v["variant"] == "v5"}
    assert len(records) == 7*64 and len(acfs) == 40
    for variant, panel in panels.items():
        assert panel.shape == (64, 252, 3)
        r, rv, volume = np.moveaxis(panel, -1, 0)
        computed = estimate(r)
        computed["acf_volume_1"] = stats.pearsonr(volume[:, :-1], volume[:, 1:], axis=1).statistic
        computed["volume_rv"] = stats.pearsonr(volume, rv, axis=1).statistic
        computed["mean_rv_pct"] = 100*rv.mean(axis=1)
        if variant in minute_k:
            computed["minute_k"] = minute_k[variant]
        for key, values in computed.items():
            close(values, [float(records[variant, seed][key]) for seed in seeds])
        monthly = np.add.reduceat(r, np.arange(0, 252, 21), axis=1)
        for array, key, count in ((r, "daily_k", "n_days"), (monthly, "k_21d", "n_blocks")):
            assert array.size == pooled[variant][count]
            close(stats.kurtosis(array.ravel(), fisher=False), pooled[variant][key])
        if variant == "v5":
            for (metric, lag), row in acfs.items():
                x = r if metric == "r" else np.abs(r)
                y = stats.pearsonr(x[:, :-lag], x[:, lag:], axis=1).statistic
                close([y.mean(), *np.percentile(y, [10, 90])],
                      [float(row[k]) for k in ("mean", "p10", "p90")])


def check_course():
    records = read(COURSE / "summary.csv") + read(COURSE / "minute_summary.csv")
    values = {(r["variant"], r["metric"]): r for r in records}

    with np.load(COURSE.parent / "daily-stylized-facts/daily.npz") as data:
        for name, panel in zip(("v5", "short", "long"), data["paths"]):
            assert panel.shape == (64, 252, 3)
            for key, x in estimate(panel[:, :, 0]).items():
                close(x.mean(), float(values[name, key]["mean"]))
                close(x.std(ddof=1), float(values[name, key]["sd"]))
            close(panel[:, :, 1].mean()*100, float(values[name, "rv1_pct"]["mean"]))
    for filename, summary in (("by_seed.csv", "summary.csv"), ("minute_by_seed.csv", "minute_summary.csv"),
                              ("length_by_seed.csv", "length_summary.csv")):
        runs = read(COURSE / filename)
        for row in read(COURSE / summary):
            group = [v for v in runs if v["variant"] == row["variant"]]
            if not group:
                assert row["variant"] in ("SPY", "GSPC", "gaussian", "gaussian_2305")
                continue
            assert len(group) == int(row["n"]) == len({v["seed"] for v in group})
            x = np.array([float(v[row["metric"]]) for v in group])
            close([x.mean(), x.std(ddof=1)], [float(row["mean"]), float(row["sd"])])
    with np.load(COURSE / "long_paths.npz") as data:
        np.testing.assert_array_equal(data["seeds"], np.arange(113720000, 113720032))
        assert data["daily"].shape == (32, 2305)
        long_rows = read(COURSE / "length_summary.csv")
        long_cells = {(r["variant"], r["metric"]): r["mean"] for r in long_rows}
        reference = json.loads((COURSE / "course_reference.json").read_text())
        assert reference["returns"] == data["daily"].shape[1]
        for key in DAY:
            close(reference["facts"][key], float(long_cells["GSPC", key]))
        for sample, length in (("first_252", 252), ("full_2305", 2305)):
            est = estimate(data["daily"][:, :length])
            for row in long_rows:
                if row["variant"] == sample and row["metric"] in est:
                    x = est[row["metric"]]
                    close([x.mean(), x.std(ddof=1)], [float(row["mean"]), float(row["sd"])])


def check_family(cases):
    raw = []
    for vector, sign_test, record in cases:
        x = np.array(vector)
        assert len(x) == int(record["n"])
        if sign_test:
            assert not np.any(x == 0)
            k = np.count_nonzero(x < 0)
            prob = stats.binom.sf(k-1, len(x), 0.5)
            lo, hi = stats.binomtest(k, len(x)).proportion_ci()
            effect, statistic = k/len(x), k
        else:
            effect = x.mean()
            se = x.std(ddof=1)/np.sqrt(len(x))
            statistic = effect/se
            prob = stats.t.sf(statistic, len(x)-1)
            lo, hi = stats.t.interval(.95, len(x)-1, loc=effect, scale=se)
        assert np.isclose(prob, float(record["p"]), atol=0, rtol=1e-10)
        if "h1" in record:
            target = [float(record[k]) for k in ("h1", "t", "ci_low", "ci_high")]
        else:
            target = [record["effect"], record["statistic"], *record["ci95"]]
        close([effect, statistic, lo, hi], target)
        raw.append(prob)
    m = len(raw)
    for p, (_, _, obj) in zip(raw, cases):
        adjusted = min(1., max(q*(m-i) for i, q in enumerate(sorted(raw)) if q <= p))
        assert np.isclose(adjusted, float(obj["p_holm"]), rtol=1e-10, atol=0)
        assert (adjusted < .05) == (str(obj["reject"]) == "True")


def check_pairs():
    pairs = read(V5 / "replications.csv")
    raw = {(int(r["seed"]), float(r["depth"]), int(r["gamma"]), int(r["dynamic"])): r for r in pairs}
    assert len(raw) == len(pairs) == 64*20
    cases = json.loads((V5 / "tests.json").read_text())["tests"]

    def delta(d, gamma, field):
        return np.array([float(raw[i, d, gamma, 1][field]) - float(raw[i, d, gamma, 0][field])
                         for i in range(20261122, 20261186)])
    h1 = delta(.5, -1, "day") - delta(2., -1, "day")
    h2 = (delta(.5, -1, "last") - delta(.5, -1, "previous") -
          delta(2., -1, "last") + delta(2., -1, "previous"))
    check_family([(h1, False, cases["H1_day"]), (h2, False, cases["H2_last_hour"]),
                  (delta(1., 1, "day"), True, cases["H3_positive_gamma"])])
    observations = read(COURSE / "hedge_pairs.csv")
    assert len({(r["variant"], r["seed"]) for r in observations}) == len(observations) == 128
    tests = json.loads((COURSE / "hedge_tests.json").read_text())
    assert len(tests) == 6
    check_family([([float(r[t["hypothesis"]]) for r in observations if t["variant"] == r["variant"]],
                   t["hypothesis"] == "H3", t) for t in tests])
    sizes = read(SIZE / "pairs.csv")
    assert len({(r["scale"], r["seed"]) for r in sizes}) == len(sizes) == 640
    size_tests = read(SIZE / "summary.csv")
    assert len(size_tests) == 5
    family = []
    for test in size_tests:
        group = [r for r in sizes if r["scale"] == test["scale"]]
        x = [float(r["thin_active"]) - float(r["thin_fixed"])
             - float(r["deep_active"]) + float(r["deep_fixed"]) for r in group]
        close(x, [float(r["H1"]) for r in group])
        family.append((x, False, test))
    check_family(family)


def check_cohorts():
    repeated = read(COURSE / "hedge_pairs.csv")
    assert {(r["variant"], int(r["seed"])) for r in repeated} == {
        (v, s) for v in ("v5", "normal_constant") for s in range(113700000, 113700064)}
    positions = read(SIZE / "pairs.csv")
    assert {(float(r["scale"]), int(r["seed"])) for r in positions} == {
        (f, s) for f in (.5, .75, 1., 1.5, 2.) for s in range(113710000, 113710128)}
    audit = json.loads((COURSE / "integrity.json").read_text())
    assert audit["matched"] and audit["paths"] == 3*64
    assert audit["burn_in"] == 390 and audit["minutes_per_path"] == 390*252
    assert sum(audit["agents"].values()) == 100
    errors = audit["max_absolute_error"]
    assert errors["cash_error"] < 1e-4 and errors["shares_error"] < 1e-6
    assert errors["price_error"] < 1e-12 and errors["clearing_error"] < 1e-12


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so all assertions are checked")
    check_cohorts()
    check_paths()
    check_course()
    check_pairs()
    print("OK: 252 and 2,305 sessions, 3 + 6 + 5 paired tests, confidence intervals and Holm decisions.")
