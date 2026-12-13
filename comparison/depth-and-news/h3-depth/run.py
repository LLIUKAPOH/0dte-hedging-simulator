# OpenAI Codex (https://openai.com/codex/).
"""Seed-paired H3 on a fixed depth grid; frozen release engines. OpenAI Codex."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEEDS = tuple(range(20261122, 20261186))
DEPTHS = (.5,.75,1.,1.25,1.5,1.75,2.,2.25,2.5,3.,4.,6.,8.,12.)
ORIGINAL = {.5,.75,1.,1.5,2.}

def write(name, rows):
    with (HERE / name).open("w",newline="") as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)

def run(version):
    release=ROOT/version
    sys.path.insert(0,str(release))
    from settings import fitted
    from market import simulate_batch
    from inference import realized_vols
    fit,spec,third=fitted()
    response={"news_pass": third} if version=="v5" else {}
    rows=[]
    with (release/"results/replications.csv").open() as f:
        ref={(int(r["seed"]),float(r["depth"]),int(r["dynamic"])):float(r["day"])
             for r in csv.DictReader(f) if int(r["gamma"])==1}
    for depth in DEPTHS:
        modes=[]
        for dynamic in (False,True):
            batch=simulate_batch(SEEDS,depth,1,dynamic,fit["minute_sigma"],version=3,
                                 seasonality=fit["seasonality"],volatility_model=spec,**response)
            rv=realized_vols(batch["returns"])["day"]
            if not np.isfinite(rv).all():
                raise ValueError("Nonfinite RV")
            if depth in ORIGINAL:
                np.testing.assert_allclose(rv,[ref[s,depth,int(dynamic)] for s in SEEDS],atol=1e-12,rtol=0)
            modes.append(rv)
        for s,f,d in zip(SEEDS,*modes):
            rows.append(dict(version=version,depth=depth,seed=s,rv_frozen=f,rv_dynamic=d,delta_rv_pp=d-f))
    write(version+"_seeds.csv",rows)

def summarize():
    sys.path.insert(0,str(ROOT/"v5"))
    from inference import holm,sign_test
    rows=[]
    for version in ("v4","v5"):
        with (HERE/(version+"_seeds.csv")).open() as f:
            data=list(csv.DictReader(f))
        for depth in DEPTHS:
            group=[r for r in data if float(r["depth"])==depth]
            assert [int(r["seed"]) for r in group]==list(SEEDS)
            x=np.array([float(r["delta_rv_pp"]) for r in group])
            s=sign_test(x)
            rows.append(dict(version=version,depth=depth,stabilized=s["statistic"],n=s["n"],ties=s["ties"],
                             fraction=s["effect"],ci_low=s["ci95"][0],ci_high=s["ci95"][1],
                             median_delta_pp=s["median_delta_pp"],mean_delta_pp=x.mean(),p=s["p"]))
    for row,adj in zip(rows,holm([r["p"] for r in rows])):
        row.update(p_holm=adj,support=adj<.05)
    write("summary.csv",rows)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("step",choices=("v4","v5","summarize"))
    step=p.parse_args().step
    if step=="summarize":
        summarize()
    else:
        run(step)
