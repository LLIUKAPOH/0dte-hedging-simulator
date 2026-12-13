# OpenAI Codex (https://openai.com/codex/).
"""Run the original released engine without refitting. OpenAI Codex."""
import argparse
import csv
import sys
from pathlib import Path
import numpy as np
from design import GRID, HERE, ROOT, SEEDS

def run(version,block):
    sys.path.insert(0,str(ROOT/version))
    from settings import fitted
    from market import simulate_batch
    from inference import realized_vols
    fit,spec,third=fitted()
    opts={"news_pass": third} if version=="v5" else {}
    seeds=SEEDS[block*64:(block+1)*64]
    rows=[]
    for depth in GRID[version]:
        modes=[]
        for dynamic in (False,True):
            batch=simulate_batch(seeds,depth,1,dynamic,fit["minute_sigma"],version=3,
                                 seasonality=fit["seasonality"],volatility_model=spec,**opts)
            rv=realized_vols(batch["returns"])["day"]
            if not np.isfinite(rv).all() or (rv<0).any():
                raise ArithmeticError("Invalid daily RV")
            if max(batch["shares_error"])>1e-6 or max(batch["cash_error"])>1e-4:
                raise ArithmeticError("Ledger conservation failed")
            modes.append(rv)
        for seed,f,d in zip(seeds,*modes):
            rows.append((version,depth,seed,f,d,d-f))
    dest=HERE/"results"
    dest.mkdir(exist_ok=True)
    path=dest/f"{version}_block{block+1}.csv"
    tmp=path.with_suffix(".tmp")
    with tmp.open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(("version","depth","seed","frozen_rv","dynamic_rv","delta_pp"))
        w.writerows(rows)
    tmp.replace(path)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("version",choices=("v4","v5"))
    p.add_argument("block",type=int,choices=range(1,5))
    a=p.parse_args()
    run(a.version,a.block-1)
