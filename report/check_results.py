"""Read-only checks for the v5 teaching tables and paired tests (no network).

Run: v5/.venv/bin/python report/check_results.py
Prepared with OpenAI Codex (https://openai.com/codex/).
"""
import csv
from decimal import Decimal, ROUND_HALF_UP
from html import unescape
import json
from pathlib import Path
import re

import numpy as np
from scipy import stats

# Localized text for the Russian edition of the report.
import json as _json
RU = _json.loads((Path(__file__).resolve().parents[0] / "Report.ru.json").read_text(encoding="utf-8"))

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parent
COURSE = ROOT / "comparison/SPY-market-data/course-validation"
SIZE = ROOT / "comparison/hypothesis-checks/h1-position-size"
V5 = ROOT / "v5/results"
FULL = (REPORT / RU["full_manuscript"]).read_text()
SHORT_PATH = REPORT / RU["short_manuscript"]
DAY = ["annual_vol_pct", "kurtosis", "acf_r_1", "acf_abs_1", "acf_abs_5", "acf_abs_20", "leverage"]
MINUTE = ["minute_k", "acf_r_1min", "acf_abs_1min", "reversal_pct", "over_3sd_pct", "rv1_pct", "rv5_pct"]


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def fmt(x, places, signed=False):
    value = Decimal(str(x)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    sign = "−" if value < 0 else "+" if signed and value > 0 else ""
    return sign + format(abs(value), "f").replace(".", ",")


def probability(p):
    p = float(p)
    if p >= .001:
        return "1" if p == 1 else fmt(p, 4)
    mantissa, exponent = format(p, ".2e").split("e")
    # The HTML reader strips the superscript tags.
    return mantissa.replace(".", ",") + "·10" + str(int(exponent)).replace("-", "−")


def test_cells(row):
    is_share = "fraction" in row["unit"]

    def value(x):
        return fmt(100*x, 2) + "%" if is_share else fmt(x, 4)

    ci = "[" + "; ".join(map(value, row["ci95"])) + "]"
    statistic = (f'{row["statistic"]}{RU["count_separator"]}{row["n"]}' if is_share
                 else "t = " + fmt(row["statistic"], 2))
    return [value(row["effect"]), ci, statistic, probability(row["p"]), probability(row["p_holm"])]


def table(name, doc=FULL):
    start = doc.index(f'id="{name}"')
    tbody = doc[start:].split("<tbody>", 1)[1].split("</tbody>", 1)[0]
    return [[unescape(re.sub(r"<[^>]*>", "", x)).strip()
             for x in re.findall(r"<td\b[^>]*>(.+?)</td>", tr, re.S)]
            for tr in re.findall(r"<tr\b[^>]*>(.+?)</tr>", tbody, re.S)]


def check_table(name, wanted, doc=FULL):
    actual = [row[1:] for row in table(name, doc)]
    if actual != wanted:
        raise AssertionError(f"{name}: {actual} vs. {wanted}")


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

    def number(variant, metric, places, field="mean"):
        return fmt(values[variant, metric][field], places)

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
    daily = []
    for k, d in zip(DAY, [2, 2, 3, 3, 3, 3, 3]):
        daily.append([number("SPY", k, d), number("v5", k, d), number("v5", k, d, "sd")] +
                     [number(v, k, d) for v in ("short", "long", "gaussian")])
    check_table("course-stats", daily)
    if SHORT_PATH.is_file():
        check_table("course-short", [r[:3] for r in daily], SHORT_PATH.read_text())
    check_table("active-facts", [
        [number(v, k, d) for v in ("SPY", "v5", "short", "long")]
        for k, d in zip(MINUTE + ["acf_volume_1", "volume_rv"], [2, 3, 3, 2, 2, 3, 3, 3, 3])])
    check_table("ablations", [
        [number(v, k, d) for k, d in zip(
            ["minute_k", "kurtosis", "acf_abs_1", "acf_volume_1", "volume_rv"], [2, 2, 3, 3, 3])]
        for v in ("v5", "normal_news", "independent_days", "constant_days", "normal_constant")])
    train = read(COURSE.parent / "news-response-calibration/results/validation.csv")
    check_table("minute-check", [[fmt(float(r[k])*m, d) for r in train] for k, m, d in
                                 [("day_RV_pct", 1, 3), ("acf1", 1, 3), ("abs_acf1", 1, 3),
                                  ("excess_kurtosis", 1, 2), ("frac_over_3_day_sd", 100, 2)]])
    with np.load(COURSE / "long_paths.npz") as data:
        assert data["daily"].shape == (32, 2305)
        long_rows = read(COURSE / "length_summary.csv")
        long_cells = {(r["variant"], r["metric"]): r["mean"] for r in long_rows}
        check_table("course-length", [
            [fmt(long_cells[name, key], places) for key, places in zip(DAY, [2, 2, 3, 3, 3, 3, 3])]
            for name in ("GSPC", "full_2305", "gaussian_2305")])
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
    assert len(raw) == 64*20
    cases = json.loads((V5 / "tests.json").read_text())["tests"]
    check_table("base-test-values", [test_cells(cases[k]) for k in
                               ("H1_day", "H2_last_hour", "H3_positive_gamma")])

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
    check_family([([float(r[t["hypothesis"]]) for r in observations if t["variant"] == r["variant"]],
                   t["hypothesis"] == "H3", t) for t in tests])
    sizes = read(SIZE / "pairs.csv")
    assert len({(r["scale"], r["seed"]) for r in sizes}) == len(sizes) == 640
    size_tests = read(SIZE / "summary.csv")
    family = []
    for test in size_tests:
        group = [r for r in sizes if r["scale"] == test["scale"]]
        x = [float(r["thin_active"]) - float(r["thin_fixed"])
             - float(r["deep_active"]) + float(r["deep_fixed"]) for r in group]
        close(x, [float(r["H1"]) for r in group])
        family.append((x, False, test))
    check_family(family)
    for tr, r in zip(table("size-check"), size_tests, strict=True):
        assert float(tr[0].replace("−", "-").replace(",", ".")) == float(r["signed_units"])
        assert tr[1] == fmt(r["h1"], 4, True)
        assert tr[2] == f'[{fmt(r["ci_low"], 4)}; {fmt(r["ci_high"], 4)}]'
        assert tr[3:] == [fmt(r["t"], 2), probability(r["p"]), probability(r["p_holm"])]
    check_table("new-tests", [test_cells(t) for t in tests])


def check_position_appendices():
    """Compare both sets of printed rows with the original joint family of 36."""
    summary = read(SIZE.parent / "h123-position-size/summary.csv")
    assert len(summary) == 36
    english = (REPORT / "Report.html").read_text()
    for panel in ("A", "B"):
        for h in ("H1", "H2", "H3"):
            rows = sorted((r for r in summary if r["panel"] == panel and r["hypothesis"] == h),
                          key=lambda r: float(r["units_abs"]))
            assert [float(r["units_abs"]) for r in rows] == [325, 487.5, 650, 812.5, 975, 1300]
            name = f"size-{panel.lower()}-{h.lower()}"
            for en, doc in [(False, FULL), (True, english)]:
                actual = table(name, doc)
                for row, cells in zip(rows, actual, strict=True):
                    assert int(row["n"]) == 128 and int(row["ties"]) == 0
                    reject = float(row["p_holm"]) < .05
                    assert reject == (row["reject"] == "True")
                    units = float(row["signed_units"])
                    label = fmt(units, int(units % 1 != 0), signed=True)
                    def estimate(key):
                        x = Decimal(row[key])
                        return fmt(x * 100, 2) if h == "H3" else fmt(x, 4, signed=key == "estimate")
                    bounds = "[" + "; ".join(map(estimate, ("ci_low", "ci_high"))) + "]"
                    stat = row["statistic"] if h == "H3" else fmt(row["statistic"], 2)
                    wanted = [label, estimate("estimate"), bounds, stat,
                              probability(row["p"]), probability(row["p_holm"])]
                    if en:
                        wanted = [s.replace(",", ".").replace("; ", ", ") for s in wanted]
                        wanted[0] = wanted[0].replace("1300", "1,300")
                    wanted.append(("Yes" if reject else "No") if en else (RU["yes"] if reject else RU["no"]))
                    assert cells == wanted, (name, cells, wanted)


def check_depth_panel():
    """Cross-check each displayed combination against the pooled-phase experiment."""
    source = ROOT / "comparison/hedge-frequency-and-rv/h3-schedule-grid-replication"
    snapshot = json.loads(FULL.split('id="depth-values">', 1)[1].split("</script>", 1)[0])
    english = (REPORT / "Report.html").read_text()
    other = json.loads(english.split('id="depth-values">', 1)[1].split("</script>", 1)[0])
    assert other == {depth: [depth, data[1]] for depth, data in snapshot.items()}
    intervals = [1, 3, 5, 15]
    assert len(snapshot) == 40 and all(len(s[1]) == 32 for s in snapshot.values())
    seen = set()
    for row in read(source / "summary.csv"):
        if row["clock"] != "pooled":
            continue
        depth = format(float(row["depth"]), "g")
        assert int(row["n"]) == 256 and int(row["gamma"]) in (-1, 1)
        cell = 16*int(row["gamma"] == "-1")
        cell += 4*intervals.index(int(row["hedge"])) + intervals.index(int(row["rv_minutes"]))
        assert (depth, cell) not in seen
        seen.add((depth, cell))
        assert snapshot[depth][1][cell] == [int(row["wins"]), float(row["mean_pp"]), row["direction"]]
    assert len(seen) == 1280


if __name__ == "__main__":
    check_paths()
    check_course()
    check_pairs()
    check_position_appendices()
    check_depth_panel()
    print("OK: 252 and 2,305 sessions, 3 + 6 + 5 paired tests, 36 sensitivity tests and 1,280 depth cells in both languages.")
