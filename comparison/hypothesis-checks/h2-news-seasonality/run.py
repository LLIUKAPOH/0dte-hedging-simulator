# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Seasonality intervention in the frozen v5 auction."""
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t, ttest_1samp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
sys.path.insert(0, str(HERE.parent / "h2-hour-boundaries"))
from inference import holm
from market import simulate_batch
from settings import fitted
from verify_v5 import DEPTHS, SEEDS, STEPS, WINDOWS, measure


def profiles(values):
    spy = np.array(values)
    flat_close = spy.copy()
    flat_close[-4:] = np.sqrt(np.mean(spy[-4:] ** 2))
    return dict(spy=spy, flat=np.ones_like(spy), flat_close=flat_close,
                swap_hours=np.r_[spy[:-4], spy[-2:], spy[-4:-2]])


def write(name, header, rows):
    dest = HERE / name
    tmp = dest.with_suffix(".tmp")
    with tmp.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    tmp.replace(dest)


def stats(x):
    center = np.mean(x)
    half = t.ppf(.975, len(x)-1) * np.std(x, ddof=1) / np.sqrt(len(x))
    return center, center-half, center+half, np.count_nonzero(x > 0)


def main():
    fit, model, reaction = fitted()
    shapes = profiles(fit["seasonality"])
    weights = {k: v / np.sqrt(np.mean(v*v)) for k,v in shapes.items()}
    for k,v in weights.items():
        np.testing.assert_allclose(np.mean(v*v), 1., atol=1e-15, rtol=0)
        if k in ("flat_close", "swap_hours"):
            np.testing.assert_allclose(v[:9], weights["spy"][:9], atol=1e-15, rtol=0)
    window_rows, seed_rows, summary = [], [], []
    contrasts = {}
    for profile, shape in shapes.items():
        for start in range(0, len(SEEDS), 64):
            seeds = SEEDS[start:start+64]
            effects = {}
            for depth in DEPTHS:
                paths = [simulate_batch(seeds, depth, -1, active, fit["minute_sigma"],
                                        seasonality=shape, volatility_model=model,
                                        news_pass=reaction)["returns"] for active in (False, True)]
                for label, first in WINDOWS.items():
                    for step in STEPS:
                        values = [np.mean([measure(path[...,first:first+60], step, phase, "full")
                                           for phase in range(step)], axis=0) for path in paths]
                        effects[depth, label, step] = values[1]-values[0]
                        window_rows.extend((profile,s,depth,label,step,a,b)
                                           for s,a,b in zip(seeds,*values,strict=True))
            for step in STEPS:
                shallow, deep = [effects[d,"last",step]-effects[d,"previous",step] for d in DEPTHS]
                for s,a,b in zip(seeds,shallow,deep,strict=True):
                    contrasts[profile,s,step] = a-b
                    seed_rows.append((profile,s,step,a,b,a-b))
    archive = HERE.parent / "h2-hour-boundaries/data/seed_h2.csv"
    with archive.open() as stream:
        old = {(int(r["seed"]),int(r["step"])):float(r["full"]) for r in csv.DictReader(stream)}
    assert set(old) == {(s,k) for s in SEEDS for k in STEPS}
    error = max(abs(contrasts["spy",s,k]-v) for (s,k),v in old.items())
    assert error <= 1e-13 and np.isfinite(list(contrasts.values())).all()
    def series(profile, step):
        return np.array([contrasts[profile,s,step] for s in SEEDS])
    for p in shapes:
        for k in STEPS:
            x = series(p,k)
            summary.append((p,k,*stats(x),*stats(x-series("spy",k))))
    flat = series("flat",1)
    delta = flat-series("spy",1)
    ps = [ttest_1samp(flat,0,alternative="greater").pvalue, ttest_1samp(delta,0).pvalue]
    write("primary.csv",["test","mean_pp","ci_low","ci_high","positive","p","p_holm"],
          [(label,*stats(x),p,adj) for label,x,p,adj in
           zip(["flat_positive","flat_minus_spy"],[flat,delta],ps,holm(ps),strict=True)])
    write("summary.csv",["profile","step","h2_pp","low","high","positive",
                         "minus_spy_pp","diff_low","diff_high","diff_positive"],summary)
    write("seed_h2.csv",["profile","seed","step","shallow_change","deep_change","h2"],seed_rows)
    write("window_pairs.csv",["profile","seed","depth","hour","step","fixed","dynamic"],window_rows)
    write("profiles.csv",["block_from_open","spy","flat","flat_close","swap_hours"],
          [(i,*vals) for i,vals in enumerate(zip(*weights.values(),strict=True))])
    print(f"Verified {len(old)} reference contrasts; max error {error:.3g} pp.")


if __name__ == "__main__":
    main()
