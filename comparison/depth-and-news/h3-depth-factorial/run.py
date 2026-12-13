# OpenAI Codex (https://openai.com/codex/).
"""Four frozen news specifications × original H3 depth grid. OpenAI Codex."""
import argparse
import csv
import importlib.util
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
def load_previous_design(name, path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

previous=load_previous_design("factorial", HERE.parent/"h3-factorial"/"run.py")
depth_study=load_previous_design("depth_study", HERE.parent/"h3-depth"/"run.py")
from inference import holm, sign_test

CASES=("v4","reaction_only","amplitude_only","v5")
DEPTHS=depth_study.DEPTHS
SEEDS=previous.SEEDS

def write(name,rows):
    with (HERE/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

def run_case(case):
    fit,new,w=previous.fitted()
    model=new if case in ("v5","amplitude_only") else fit["volatility_model"]
    speed=w if case in ("v5","reaction_only") else 0.
    if case in ("v4","v5"):
        archive={(float(r["depth"]),int(r["seed"])):r for r in read(HERE.parent/"h3-depth"/(case+"_seeds.csv"))}
    at_one={int(r["seed"]):r for r in read(HERE.parent/"h3-factorial"/"seeds.csv") if r["case"]==case}
    rows=[]
    for depth in DEPTHS:
        f,d=[previous.simulate_batch(SEEDS,depth,1,dynamic,fit["minute_sigma"],version=3,
              seasonality=fit["seasonality"],volatility_model=model,news_pass=speed,audit=True) for dynamic in (False,True)]
        metrics=previous.stats_for(f,d)
        acf=float(np.corrcoef(f["returns"][...,:-1].ravel(),f["returns"][...,1:].ravel())[0,1])
        for i,seed in enumerate(SEEDS):
            row=dict(case=case,depth=depth,seed=seed,acf_control_pooled=acf,**{k:v[i] for k,v in metrics.items()})
            if case in ("v4","v5"):
                orig=archive[depth,seed]
                np.testing.assert_allclose([row['frozen_rv'],row['dynamic_rv']],[float(orig[k]) for k in ('rv_frozen','rv_dynamic')],rtol=0,atol=1e-12)
            if depth==1:
                np.testing.assert_allclose([row[k] for k in metrics],[float(at_one[seed][k]) for k in metrics],rtol=0,atol=1e-12)
            rows.append(row)
    write(case+"_seeds.csv",rows)

def summarize():
    summary,contrasts=[],[]
    values={}
    ix=np.random.default_rng(20261122).integers(0,len(SEEDS),size=(20000,len(SEEDS)))
    for case in CASES:
        raw=read(HERE/(case+"_seeds.csv"))
        for depth in DEPTHS:
            rows=[r for r in raw if float(r["depth"])==depth]
            assert [int(r["seed"]) for r in rows]==SEEDS
            e=np.array([float(r["delta"]) for r in rows])
            assert np.all(np.isfinite(e))
            values[case,depth]=e
            s=sign_test(e)
            summary.append(dict(case=case,depth=depth,stabilized=s["statistic"],n=s["n"],median_delta_pp=s["median_delta_pp"],
                                mean_delta_pp=e.mean(),p=s["p"],acf_control=float(rows[0]["acf_control_pooled"]),
                                **{k:np.mean([float(r[k]) for r in rows]) for k in ("flow_alignment","flow_square","path_feedback")}))
    for row,adj in zip(summary,holm([r["p"] for r in summary])):
        row.update(p_holm=adj,support=adj<.05)
    write("summary.csv",summary)
    for depth in DEPTHS:
        grid=np.stack([values[c,depth] for c in CASES])
        for metric,arr in (("share_pp",100*(grid<0)),("mean_rv_pp",grid)):
            for name,weights in [("reaction_old_amp",[-1,1,0,0]),("amp_old_reaction",[-1,0,1,0]),
                                 ("reaction_new_amp",[0,0,-1,1]),("amp_new_reaction",[0,-1,0,1]),
                                 ("interaction",[1,-1,-1,1])]:
                paired=np.asarray(weights)@arr
                lo,hi=np.quantile(paired[ix].mean(axis=1),[.025,.975])
                contrasts.append(dict(depth=depth,metric=metric,contrast=name,estimate=paired.mean(),ci_low=lo,ci_high=hi,
                                      interval_method=previous.bootstrap_label(paired)))
    write("contrasts.csv",contrasts)
    exact = [dict(depth=depth, contrast=name, before=before, after=after,
                  **previous.paired_stabilization(values[before,depth], values[after,depth]))
             for depth in DEPTHS for name, before, after in previous.SIMPLE_PAIRS]
    previous.adjust_pair_table(exact)
    write("exact_pairs.csv",exact)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step",choices=(*CASES,"summarize"))
    step=parser.parse_args().step
    if step=="summarize": summarize()
    else: run_case(step)
