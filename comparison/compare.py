# OpenAI Codex (https://openai.com/codex/).
"""Compare published, seed-matched runs. Original code: OpenAI Codex."""
import argparse
import csv
from itertools import product
from pathlib import Path
import numpy as np

EXPECTED = set(product(range(20261122, 20261186), (.5, .75, 1., 1.5, 2.), (-1, 1), (0, 1)))

def observations(directory):
    with (directory/"replications.csv").open() as f:
        rows=list(csv.DictReader(f))
    series={}
    for r in rows:
        key=int(r["seed"]),float(r["depth"]),int(r["gamma"]),int(r["dynamic"])
        if key in series or key not in EXPECTED:
            raise ValueError(f"{directory}: duplicate or unexpected scenario {key}")
        day, previous, last, change = (float(r[k]) for k in ("day", "previous", "last", "hour_change"))
        if not np.isfinite([day, previous, last, change]).all() or min(day, previous, last) < 0:
            raise ValueError(f"{directory}: invalid RV at {key}")
        if not np.isclose(last - previous, change, atol=1e-13, rtol=1e-11):
            raise ValueError(f"{directory}: inconsistent hour contrast at {key}")
        series[key]=r
    if series.keys() != EXPECTED:
        raise ValueError(f"{directory}: {len(EXPECTED - series.keys())} missing scenarios")
    return series

def contrasts(series):
    seeds=sorted({k[0] for k in series})
    def effect(seed, depth, gamma, window):
        return (float(series[seed,depth,gamma,1][window])-
                float(series[seed,depth,gamma,0][window]))
    return {h:np.asarray(vals) for h,vals in {
        "H1_day":[effect(s,.5,-1,"day")-effect(s,2,-1,"day") for s in seeds],
        "H2_last_hour":[effect(s,.5,-1,"hour_change")-effect(s,2,-1,"hour_change") for s in seeds],
        "H3_positive_gamma":[float(effect(s,1,1,"day")<0) if effect(s,1,1,"day")!=0 else np.nan for s in seeds],
    }.items()}

def available_mean(values):
    # A seed tied under H3 has no sign. A resample can consist entirely of ties.
    n = np.isfinite(values).sum(axis=-1)
    with np.errstate(invalid="ignore"):
        return np.nansum(values, axis=-1) / n

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("baseline","daily","final","output"):
        parser.add_argument(name,type=Path)
    a=parser.parse_args()
    data=[observations(p) for p in [a.baseline,a.daily,a.final]]
    v3,daily,v4=map(contrasts,data)
    out=[]
    for key,old in v3.items():
        rng=np.random.default_rng(15643)
        idx=rng.integers(len(old),size=(10000,len(old)))
        for name,vals in [("v4-daily",daily[key]),("v4",v4[key])]:
            boots=available_mean(vals[idx])-available_mean(old[idx])
            valid=boots[np.isfinite(boots)]
            lo,hi=np.quantile(valid,[.025,.975]) if valid.size else (np.nan,np.nan)
            baseline,estimate=available_mean(old),available_mean(vals)
            out.append(dict(test=key,version=name,baseline=baseline,estimate=estimate,
                       delta=estimate-baseline,paired_boot_low=lo,paired_boot_high=hi,
                       unit="probability" if key=="H3_positive_gamma" else "volatility_pp"))
    with a.output.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
if __name__=="__main__":
    main()
