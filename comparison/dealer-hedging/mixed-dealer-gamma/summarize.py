# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Per-seed contrasts and summary tables. All RV differences are percentage points."""
import numpy as np
import pandas as pd
from scipy.stats import t, ttest_1samp
from run import HERE, SEEDS, WEIGHTS, matrix
from inference import holm

KEY = ["p","depth","news","rv_step","seed"]
CELL = KEY[:-1] + ["hedge"]
TOL = 1e-12


def statistics(frame, keys, field):
    x = frame.assign(lower=frame[field]<-TOL, higher=frame[field]>TOL,
                     lower_01=frame[field]<-.01, higher_01=frame[field]>.01)
    g = x.groupby(keys,observed=True)
    s = g[field].agg(["size","mean","median","sem"])
    s["ci_low"] = s["mean"]-t.ppf(.975,s["size"]-1)*s["sem"]
    s["ci_high"] = 2*s["mean"]-s["ci_low"]
    return s.join(g[["lower","higher","lower_01","higher_01"]].sum()).drop(columns="sem")


def save(frame, name):
    frame.to_csv(HERE/name,float_format="%.12g")


def main():
    a = pd.read_csv(HERE/"pairs.csv.gz",dtype={"p":str})
    assert len(a)==(5*12+1)*256*5*4
    assert not a.duplicated(KEY+["hedge"]).any() and np.isfinite(a.select_dtypes("number")).all().all()
    assert set(a.seed)==set(SEEDS)
    fields = ["rv","rv_open","last","previous","market_volume_per_day","dealer_pnl_day"]
    control = a[a.hedge==0].set_index(KEY)[fields].add_suffix("_fixed")
    df = a[a.hedge>0].join(control,on=KEY,validate="many_to_one").copy()
    for c in fields:
        df[c+"_gap"] = df[c]-df[c+"_fixed"]
    df["hour_change"] = df.last_gap-df.previous_gap
    summary = statistics(df,CELL,"rv_gap").join(df.groupby(CELL)[
        ["rv","rv_fixed","rv_open_gap","last_gap","previous_gap","price_abs_pct",
         "gross_per_day","abs_net_per_day","market_volume_per_day_gap","dealer_pnl_day_gap"]].mean())
    save(summary,"grid.csv")
    prim = df[(df.depth==1)&(df.news==1)&(df.hedge==3)&(df.rv_step==5)&df.p.isin(["0.25","0.5","0.75"])]
    base = statistics(prim,["p"],"rv_gap")
    base["p_t"]=[ttest_1samp(g.rv_gap,0).pvalue for _,g in prim.groupby("p")]
    base["p_holm"]=holm(base.p_t)
    save(base,"primary.csv")
    keyed = df.set_index(KEY)
    direct = df[df.hedge!=3].join(keyed[keyed.hedge==3].rv.rename("rv3"),on=KEY)
    direct["three_minus_other"] = direct.rv3-direct.rv
    save(statistics(direct,CELL,"three_minus_other"),"direct.csv")
    contrast_keys = ["p","news","rv_step","seed","hedge"]
    shallow = df[df.depth==.5].set_index(contrast_keys)
    deep = df[df.depth==2].set_index(contrast_keys)
    hours = (shallow[["rv_gap","hour_change"]]-deep[["rv_gap","hour_change"]]).reset_index()
    groups = [c for c in contrast_keys if c!="seed"]
    save(pd.concat({m:statistics(hours,groups,f) for m,f in (("H1","rv_gap"),("H2","hour_change"))},
                   names=["contrast"]), "depth_hours.csv")
    df["net_sign"]=np.select([df.net_fraction < -TOL,df.net_fraction > TOL],["minus","plus"],"zero")
    save(statistics(df[df.p=="0.5"],CELL+["net_sign"],"rv_gap"),"net_sign.csv")
    positions = []
    for p in (0,.25,.5,.75,1,"neutral"):
        for seed,sg in zip(SEEDS,matrix(SEEDS,p)):
            positions.append([seed,p,sg@WEIGHTS,*sg])
    pd.DataFrame(positions,columns=["seed","p","net_fraction",*[f"dealer{i+1}" for i in range(20)]]).to_csv(HERE/"positions.csv",index=False)
    timing = pd.read_csv(HERE/"timing.csv.gz")
    tk = ["composition","clock","hedge","rv_step"]
    assert len(timing)==256*3*2*3*4 and not timing.duplicated(tk+["seed"]).any()
    save(statistics(timing,tk,"gap_pp").join(timing.groupby(tk)[["price_abs_pct","gross_per_day","abs_net_per_day"]].mean()),"timing_summary.csv")
    # Independent agreement between the core panel and the clock diagnostic.
    sync = timing.query("clock=='sync' and composition!='daily'").copy()
    sync["p"]=sync.composition.map({"neutral":"neutral","persistent":"0.5"})
    matched = sync.merge(df.query("depth==1 and news==1"),on=["p","seed","hedge","rv_step"],validate="one_to_one")
    assert len(matched)==len(sync)
    np.testing.assert_allclose(matched.gap_pp,matched.rv_gap,atol=1e-12,rtol=0)
    netzero = df[df.p=="neutral"]
    assert netzero.rv_gap.abs().max()<TOL and netzero.gross_per_day.min()>0


if __name__=="__main__":
    main()
