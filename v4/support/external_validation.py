# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Held-out SPY and option-free simulation, after freezing. Original code: OpenAI Codex."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import json
import numpy as np
from experiment import SEEDS, write_rows
from market import simulate_batch
from settings import ROOT, fitted
from support.validation import facts

def diagnostics(r, sigma):
    x=np.asarray(r).reshape(-1,390)
    daily=np.sqrt((x*x).sum(axis=1))
    return dict(**facts(x,sigma),
        daily_rv_cv=float(daily.std()/daily.mean()),
        fraction_above_3_own_sigma=float(np.mean(abs(x)>3*x.std())),
        fraction_above_3_day_sigma=float(np.mean(abs(x)>3*x.std(axis=1,keepdims=True))))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-spy",action="store_true",help="Rebuild empirical aggregates from pinned minute source")
    args=parser.parse_args()
    fit,chosen,digest=fitted()
    cal=json.loads((ROOT/"data/calibration.json").read_text())
    sigma=cal["minute_sigma"]
    benchmark=ROOT/"data/new_period_facts.json"
    if args.refresh_spy or not benchmark.exists():
        from support.new_period import load_holdout
        grid,dates=load_holdout()
        snapshot=dict(start=str(dates[0]),end=str(dates[-1]),facts=diagnostics(grid,sigma))
        benchmark.write_text(json.dumps(snapshot,indent=2,allow_nan=False)+"\n")
    observed=json.loads(benchmark.read_text())
    rows=[dict(market="SPY_Q1_2023",**observed["facts"])]
    for name,model in [("v3_neutral",None),("v4_daily_gaussian",fit["gaussian_volatility_model"]),
                        ("release",chosen)]:
        r=simulate_batch(SEEDS,1,0,False,sigma,version=1,seasonality=cal["train"]["half_hour_rms"] if model is None else fit["seasonality"],
                         volatility_model=model)["returns"]
        rows.append(dict(market=name,**diagnostics(r,sigma)))
    output=ROOT/"results"
    output.mkdir(exist_ok=True)
    write_rows(output/"external_validation.csv",rows)
    print(f"Frozen fit {digest}; SPY {observed['start']} .. {observed['end']}, n={observed['facts']['days']}")
if __name__=="__main__":
    main()
