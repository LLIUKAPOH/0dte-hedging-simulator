# OpenAI Codex (https://openai.com/codex/).
"""Boundary sensitivity of v5 H2 on the paired 48M cohort. Prepared with OpenAI Codex."""
import argparse
import csv
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import sys
from tempfile import NamedTemporaryFile

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "hedge-frequency-and-rv/h3-clock-checks"))
from phase_replication import mean_session_rv

spec = spec_from_file_location("report_reference", HERE.parent / "h3-rv-report-check/run.py")
reference = module_from_spec(spec)
spec.loader.exec_module(reference)
from inference import holm

SEEDS = reference.SEEDS
STEPS = reference.STEPS
DEPTHS = (.5, 2.)
WINDOWS = {"previous": (270, 330), "last": (330, 390)}
TREATMENTS = ("frozen", "active")
PAIR_FILE = HERE / "data/phase_pairs.csv"
RESULTS = HERE / "results"


def write(path, rows):
    with NamedTemporaryFile(mode="w", newline="", delete=False, dir=path.parent) as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    Path(target.name).replace(path)


def included_bounds(k, q, rule):
    if k not in STEPS or q not in range(k):
        raise ValueError("Invalid step or phase")
    if rule == "full" or (rule == "equal" and k == 1):
        return 0, 60
    if rule == "equal" or (k == 1 and rule == "literal_equal_59"):
        return q, q+60-k
    raise ValueError(f"Invalid boundary rule: {rule}")


def rules(k):
    return ("full", "equal", "literal_equal_59") if k == 1 else ("full", "equal")


def session_rv(returns, k, q, rule):
    if returns.shape[-1] != 60:
        raise ValueError("Expected a 60-minute window")
    if rule == "literal_equal_59" and k != 1:
        raise ValueError("59-minute diagnostic is defined only for k=1")
    coverage = "full" if rule == "equal" and k == 1 else rule
    return mean_session_rv(returns, k, q, "equal" if coverage == "literal_equal_59" else coverage)


def independent_rv(returns, k, q, rule):
    # Reconstruct block returns by subtracting cumulative log prices at clock boundaries.
    start, stop = included_bounds(k, q, rule)
    clock = np.arange(q, 61, k)
    cuts = [start, *(t for t in clock if start < t < stop), stop]
    path = np.concatenate((np.zeros((*returns.shape[:-1], 1)), np.cumsum(returns, axis=-1)), axis=-1)
    delta = np.diff(path[..., cuts], axis=-1)
    return (100*np.sqrt(np.square(delta).sum(axis=-1))).mean(axis=1)


def generate():
    rows = []
    for d in DEPTHS:
        for start in range(0, len(SEEDS), 64):
            seeds = SEEDS[start:start+64]
            paths = reference.paired_paths(seeds, -1, d)
            for window, (left, right) in WINDOWS.items():
                chunks = [path[...,left:right] for path in paths]
                for k in STEPS:
                    for q in range(k):
                        for rule in rules(k):
                            paired = [session_rv(chunk, k, q, rule) for chunk in chunks]
                            for chunk, values in zip(chunks, paired, strict=True):
                                np.testing.assert_allclose(values, independent_rv(chunk, k, q, rule),
                                                           rtol=0, atol=1e-13)
                            rows.extend(dict(seed=s, depth=d, window=window, step=k, phase=q,
                                             rule=rule, frozen=a, active=b)
                                        for s,a,b in zip(seeds, *paired, strict=True))
    write(PAIR_FILE, rows)


def read_data():
    cells = {}
    with PAIR_FILE.open(newline="") as source:
        for r in csv.DictReader(source):
            key = float(r["depth"]), r["window"], int(r["step"]), int(r["phase"]), r["rule"]
            seed = int(r["seed"])
            group = cells.setdefault(key, {})
            if seed in group:
                raise ValueError(f"Duplicate pair: {key}, {seed}")
            group[seed] = [float(r[t]) for t in TREATMENTS]
    expected = {(d,w,k,q,c) for d in DEPTHS for w in WINDOWS for k in STEPS for q in range(k)
                for c in rules(k)}
    if set(cells) != expected or any(set(x) != set(SEEDS) for x in cells.values()):
        raise ValueError("Incomplete seed/phase panel")
    panel = {key: np.array([cell[s] for s in SEEDS]) for key,cell in cells.items()}
    if any(not np.isfinite(x).all() or (x < 0).any() for x in panel.values()):
        raise ValueError("Invalid RV")
    return panel


def check_full(means):
    checked = 0
    with (reference.HERE / "window_pairs.csv").open(newline="") as source:
        for r in csv.DictReader(source):
            if int(r["gamma"]) != -1 or r["window"] not in WINDOWS:
                continue
            key = float(r["depth"]), r["window"], int(r["rv_minutes"]), "full"
            values = means[key][int(r["seed"])-SEEDS[0]]
            np.testing.assert_array_equal(values, [float(r[col]) for col in TREATMENTS])
            checked += len(values)
    if checked != len(DEPTHS)*len(WINDOWS)*len(STEPS)*len(SEEDS)*len(TREATMENTS):
        raise ValueError("Incomplete full-hour reference")


def h2(means, k, rule):
    def effect(d, w):
        paired = means[d,w,k,rule]
        return paired[:,1] - paired[:,0]
    return (effect(.5, "last")-effect(.5, "previous"))-(effect(2., "last")-effect(2., "previous"))


def stats_row(k, name, delta, draws, family):
    n = len(delta)
    mean = delta.mean()
    se = stats.sem(delta)
    error = stats.t.ppf(.975, n-1)*se
    boot_lo, boot_hi = np.quantile(delta[draws].mean(axis=1), [.025,.975])
    alt = {"H2_7":"greater", "shift_3":"two-sided"}.get(family)
    test = stats.ttest_1samp(delta, 0., alternative=alt) if alt else None
    return dict(step=k, contrast=name, family=family, n=n, mean_pp=mean, se_pp=se,
                ci_low=mean-error, ci_high=mean+error, boot_low=boot_lo, boot_high=boot_hi,
                median_pp=np.median(delta), positive=int((delta>0).sum()), negative=int((delta<0).sum()),
                t=test.statistic if test else None, p=test.pvalue if test else None, p_holm=None)


def summarize():
    panel = read_data()
    means = {(d,w,k,c):np.mean([panel[d,w,k,q,c] for q in range(k)], axis=0)
             for d in DEPTHS for w in WINDOWS for k in STEPS for c in rules(k)}
    check_full(means)
    draws = np.random.default_rng(20261124).integers(len(SEEDS), size=(20_000,len(SEEDS)))
    with (reference.HERE / "hypotheses.csv").open() as src:
        previous = {int(r["rv_minutes"]): r for r in csv.DictReader(src) if r["hypothesis"] == "H2"}
    raw, rows = [], []
    for k in STEPS:
        full, equal = (h2(means,k,c) for c in ("full","equal"))
        diff = equal-full
        full_row = stats_row(k,"H2_full_equal" if k==1 else "H2_full", full, draws, "H2_7")
        np.testing.assert_array_equal([full_row["mean_pp"],full_row["p"],full_row["ci_low"],full_row["ci_high"]],
                                      [float(previous[k][v]) for v in ("mean_pp","p","estimate_ci95_low","estimate_ci95_high")])
        rows.append(full_row)
        literal = h2(means,k,"literal_equal_59") if k==1 else None
        if k==1:
            np.testing.assert_array_equal(full,equal)
            rows.append(stats_row(k,"H2_literal_equal_59",literal,draws,"descriptive"))
            rows.append(stats_row(k,"literal_59_minus_full",literal-full,draws,"descriptive"))
        else:
            rows.append(stats_row(k,"H2_equal",equal,draws,"H2_7"))
            rows.append(stats_row(k,"equal_minus_full",diff,draws,"shift_3"))
        for i, s in enumerate(SEEDS):
            raw.append(dict(seed=s, step=k, full=full[i], equal=equal[i], equal_minus_full=diff[i],
                            literal_equal_59=literal[i] if k==1 else None,
                            literal_59_minus_full=literal[i]-full[i] if k==1 else None))
    for label, size in (("H2_7",7), ("shift_3",3)):
        family = [r for r in rows if r["family"]==label]
        if len(family)!=size:
            raise ValueError("Incorrect test family")
        for r,adjusted in zip(family, holm([r["p"] for r in family]),strict=True):
            r["p_holm"] = adjusted
    write(RESULTS / "h2.csv",rows)
    write(HERE / "data/seed_h2.csv",raw)
    spans=[]
    for k in STEPS:
        for q in range(k):
            for c in rules(k):
                lo, hi = included_bounds(k, q, c)
                lengths = np.diff([lo, *(i for i in range(q,61,k) if lo<i<hi), hi])
                starts = {w: 9*60+30+left for w,(left, _) in WINDOWS.items()}
                clock = {}
                for w, start in starts.items():
                    for edge, position in (("from",lo),("until",hi)):
                        hour, minute = divmod(start+position,60)
                        clock[f"{w}_{edge}_ET"] = f"{hour:02d}:{minute:02d}"
                spans.append(dict(step=k, phase=q, rule=c, kept_from=lo, kept_until_exclusive=hi,
                                  excluded_first=lo, excluded_last=60-hi, kept_minutes=hi-lo, **clock,
                                  block_lengths=" ".join(map(str,lengths))))
    write(RESULTS / "phase_coverage.csv",spans)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary-only",action="store_true")
    if not parser.parse_args().summary_only:
        generate()
    summarize()
