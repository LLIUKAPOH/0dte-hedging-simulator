# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Cross-check every common baseline RV by seed, then correct the six primary tests."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"v5"))
from inference import holm


def compare_baselines():
    strikes=pd.read_csv(HERE/"02-strikes/pairs.csv.gz").query('portfolio=="atm"').rename(
        columns={"rv_step":"step","fixed_rv":"fixed","active_rv":"active"})
    execution=pd.read_csv(HERE/"03-execution/pairs.csv.gz").query('regime=="baseline" and rule=="lag"')
    keys=["seed","depth","window","step"]
    merged=strikes.merge(execution,on=keys,validate="one_to_one",suffixes=("_s","_e"))
    assert len(merged)==len(strikes)==len(execution)==256*3*3*4
    cols=["fixed","active"]
    delta1=float(np.max(np.abs(merged[[c+"_s" for c in cols]].values-merged[[c+"_e" for c in cols]].values)))
    delta2=0.
    with np.load(HERE/"01-depth/pairs.npz") as p:
        panel=p["rv"][list(p["modes"]).index("constant")]
        ref=strikes.set_index(["sign","depth","window","step","seed"]).sort_index()
        for i,(sign,depth) in enumerate(p["markets"][:3]):
            for j,step in enumerate(p["steps"]):
                for k,w in enumerate(p["windows"]):
                    v=ref.loc[(int(sign),depth,w,step)].loc[p["seeds"],cols].to_numpy().T
                    delta2=max(delta2,float(np.abs(v-panel[i,j,k]).max()))
    assert max(delta1,delta2)<1e-8
    return dict(seed_count=256,rv_values_per_baseline=2*len(merged),
                max_error_strikes_execution_pp=delta1,max_error_strikes_depth_pp=delta2)


def run():
    checks=compare_baselines()
    rows=[]
    for r in pd.read_csv(HERE/"01-depth/primary.csv").itertuples():
        unit="pp_RV" if r.endpoint=="hedge_rv_increment_pp" else "pp_price_distance"
        rows.append((r.endpoint+"_"+r.comparison,unit,r.mean,r.ci_low,r.ci_high,r.p))
    strike=pd.read_csv(HERE/"02-strikes/direct.csv").query("primary").squeeze()
    assert strike.hypothesis=="H2" and strike.step==1
    rows.append(("multiple_strikes_H2","pp_RV",strike.change,strike.lo,strike.hi,strike.p))
    ex=pd.read_csv(HERE/"03-execution/primary.csv").iloc[0]
    rows.append((ex.test,"pp_RV",ex.mean_pp,ex.lo,ex.hi,ex.p))
    assert len(rows)==6
    t=pd.DataFrame(rows,columns=["comparison","unit","estimate","individual_lo95","individual_hi95","p"])
    t["p_holm6"]=holm(t.p)
    t.to_csv(HERE/"primary_family.csv",index=False)
    (HERE/"cross_check.json").write_text(json.dumps(checks,indent=2)+"\n")


if __name__=="__main__":
    run()
