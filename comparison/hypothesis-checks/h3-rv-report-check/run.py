# OpenAI Codex (https://openai.com/codex/).
"""H1-H3 replication on frozen v5; implementation prepared with OpenAI Codex."""
import csv
from functools import lru_cache
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from importlib.util import spec_from_file_location, module_from_spec

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
COMPARISON = HERE.parents[1]
ROOT = COMPARISON.parent
sys.path.insert(0, str(COMPARISON / "hedge-frequency-and-rv/h3-clock-checks"))
from phase_replication import driver, mean_session_rv
from inference import holm, paired_mean_test

spec = spec_from_file_location("v5_signed_grid", COMPARISON / "hedge-frequency-and-rv/h3-signed-rv-depth" / "run.py")
grid = module_from_spec(spec)
spec.loader.exec_module(grid)
SEEDS = tuple(range(48_000_000, 48_000_256))
WINDOWS = {"day": slice(None), "previous": slice(270, 330), "last": slice(330, 390)}
CONFIGS = ((-1, .5), (-1, 2.), (1, 1.))
STEPS = (1, 3, 5, 15)


def write(name, rows):
    with NamedTemporaryFile(mode="w", dir=HERE, newline="", delete=False) as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    Path(f.name).replace(HERE / name)


def paired_paths(seeds, g, d):
    params = grid.params(d, g)
    return [driver.checked_batch(seeds, interval, params)["returns"] for interval in (None, 1)]


def verify_original():
    seeds = [20261122, 20261123]
    with (ROOT / "v5/results/replications.csv").open() as src:
        ref = {(int(r["seed"]), int(r["gamma"]), float(r["depth"]), int(r["dynamic"])):
               [float(r[w]) for w in WINDOWS] for r in csv.DictReader(src) if int(r["seed"]) in seeds}
    for g, d in CONFIGS:
        for dynamic, path in enumerate(paired_paths(seeds, g, d)):
            vals = np.column_stack([mean_session_rv(path[..., sel], 1, 0, "full") for sel in WINDOWS.values()])
            np.testing.assert_allclose(vals, [ref[s, g, d, dynamic] for s in seeds], atol=1e-13, rtol=0)


def generate():
    verify_original()
    ref = {}
    with (COMPARISON / "hedge-frequency-and-rv/h3-schedule-grid-replication/pairs.csv").open() as src:
        for r in csv.DictReader(src):
            g, d = int(r["gamma"]), float(r["depth"])
            if (g, d) in CONFIGS and r["clock"] == "pooled":
                ref[g, d, int(r["seed"]), int(r["rv_minutes"])] = (float(r["rv_frozen"]), float(r["rv_1"]))
    if len(ref) != len(CONFIGS)*len(SEEDS)*len(STEPS):
        raise ValueError("Incomplete reference panel")
    rows = []
    for g, d in CONFIGS:
        for start in range(0, len(SEEDS), 64):
            seeds = SEEDS[start:start+64]
            paths = paired_paths(seeds, g, d)
            for k in STEPS:
                for w, sel in WINDOWS.items():
                    values = [np.mean([mean_session_rv(path[..., sel], k, off, "full")
                                       for off in range(k)], axis=0) for path in paths]
                    if w == "day":
                        np.testing.assert_allclose(np.column_stack(values), [ref[g, d, s, k] for s in seeds],
                                                   atol=1e-13, rtol=0)
                    for s, a, b in zip(seeds, *values, strict=True):
                        rows.append(dict(seed=s, gamma=g, depth=d, rv_minutes=k, window=w, frozen=a, active=b))
    write("window_pairs.csv", rows)
    return rows


def summarize(rows):
    data = {(r["seed"],r["gamma"],r["depth"],r["rv_minutes"],r["window"]): r["active"]-r["frozen"] for r in rows}
    if len(rows) != len(data) or len(data) != len(SEEDS)*len(CONFIGS)*len(STEPS)*len(WINDOWS):
        raise ValueError("Unexpected panel shape")
    def series(g, d, k, w):
        return np.array([data[s, g, d, k, w] for s in SEEDS])
    stats = []
    for k in STEPS:
        delta_day = series(-1,.5,k,"day") - series(-1,2.,k,"day")
        changes = [series(-1,d,k,"last") - series(-1,d,k,"previous") for d in (.5, 2.)]
        contrasts = [delta_day, changes[0]-changes[1], series(1,1.,k,"day")]
        for h, delta in zip(("H1", "H2", "H3"), contrasts, strict=True):
            mt = paired_mean_test(delta)
            lower = int((delta < 0).sum())
            nonzero = int(np.count_nonzero(delta))
            if h == "H3":
                test = binomtest(lower, nonzero, .5, alternative="greater") if nonzero else None
                ci = binomtest(lower, nonzero).proportion_ci(.95) if nonzero else (0,1)
                p, estimate = (test.pvalue, lower/nonzero) if test else (1.,None)
            else:
                ci, p, estimate = mt["ci95"], mt["p"], mt["effect"]
            stats.append(dict(hypothesis=h, rv_minutes=k, n=len(SEEDS), lower=lower, nonzero=nonzero,
                              lower_001=int((delta < -.01).sum()), estimate=estimate,
                              estimate_ci95_low=ci[0], estimate_ci95_high=ci[1], mean_pp=mt["effect"],
                              mean_boot_lo=mt["bootstrap_ci95"][0], mean_boot_hi=mt["bootstrap_ci95"][1],
                              median_pp=float(np.median(delta)), p=p, p_holm_3_minute=None,
                              p_holm_12=None))
    for row, adj in zip(stats[:3], holm([r["p"] for r in stats[:3]]), strict=True):
        row["p_holm_3_minute"] = adj
    for row, adj in zip(stats, holm([r["p"] for r in stats]), strict=True):
        row["p_holm_12"] = adj
    write("hypotheses.csv", stats)
    estimates = []
    for g, d in CONFIGS:
        for k in STEPS:
            for w in WINDOWS:
                delta = series(g,d,k,w)
                mt = paired_mean_test(delta)
                estimates.append(dict(gamma=g, depth=d, rv_minutes=k, window=w, mean_pp=mt["effect"],
                                      ci95_lo=mt["ci95"][0], ci95_hi=mt["ci95"][1],
                                      n=len(delta), lower=int((delta<0).sum())))
    write("window_effects.csv", estimates)


@lru_cache(maxsize=None)
def exact(wins, losses):
    return binomtest(wins, wins+losses).pvalue if wins+losses else 1.


def open_grid(path, cohort):
    data = {}
    with path.open() as src:
        for r in csv.DictReader(src):
            if r.get("clock", "open") != "open":
                continue
            key = int(r["gamma"]), float(r["depth"]), int(r["rv_minutes"])
            seed = int(r["seed"])
            group = data.setdefault(key, {})
            if seed in group:
                raise ValueError(f"Duplicate data for {key}, {seed}")
            group[seed] = [float(r[f"rv_{h}"]) for h in STEPS]
    keys = [(g, d, k) for g in (-1, 1) for d in grid.DEPTHS for k in STEPS]
    if set(keys) != set(data):
        raise ValueError("Missing or extra grid cell")
    out = []
    for key in keys:
        group = data[key]
        if set(group) != set(cohort):
            raise ValueError("Missing or extra seed")
        x = np.array([group[s] for s in cohort])
        for cmp in (1, 5, 15):
            delta = x[:,1] - x[:,STEPS.index(cmp)]
            wins, losses = int((delta<0).sum()), int((delta>0).sum())
            out.append(dict(gamma=key[0], depth=key[1], rv_minutes=key[2], reference=cmp, lower=wins,
                            higher=losses, mean_pp=float(delta.mean()), p=exact(wins,losses)))
    for r, adj in zip(out, holm([r["p"] for r in out]), strict=True):
        r["p_holm_960"] = adj
        r["direction"] = "unresolved" if adj >= .05 else ("lower" if r["lower"]>r["higher"] else "higher")
    winners = {}
    for i, key in enumerate(keys):
        directions=[r["direction"] for r in out[3*i:3*i+3]]
        winners[key] = "3" if directions==["lower"]*3 else ("other" if "higher" in directions else "unresolved")
    return out, winners


def compare_grids():
    first, old = open_grid(COMPARISON / "hedge-frequency-and-rv/h3-signed-rv-depth/raw.csv", grid.SEEDS)
    second, new = open_grid(COMPARISON / "hedge-frequency-and-rv/h3-schedule-grid-replication/pairs.csv", SEEDS)
    write("open_direct.csv", [dict(cohort=cohort, **r) for cohort, rows in (("45M",first),("48M",second)) for r in rows])
    write("open_winners.csv", [dict(gamma=g, depth=d, rv_minutes=k, old=old[g,d,k], new=v)
                               for (g,d,k),v in new.items()])


if __name__ == "__main__":
    summarize(generate())
    compare_grids()
