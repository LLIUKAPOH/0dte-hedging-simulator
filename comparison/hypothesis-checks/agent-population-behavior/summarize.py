# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Validate archived v5 windows and calculate H1–H3 and paired changes."""
import numpy as np
import pandas as pd
from scipy.stats import binomtest, t, ttest_1samp

from population_study import HERE, SCENARIOS, SEEDS, STEPS
from inference import holm
from holm_history import DIAGNOSTIC, population_rows


def interval(x):
    mean = x.mean()
    half = t.ppf(.975,len(x)-1)*x.std(ddof=1)/np.sqrt(len(x))
    return mean-half, mean+half


def save(frame, name):
    frame.to_csv(HERE/name,index=False,float_format="%.13g")


def adjust(df, field):
    df[field+"_holm"] = np.nan
    for primary in (True,False):
        mask = (df.step.eq(1)==primary) & df[field].notna()
        df.loc[mask,field+"_holm"] = holm(df.loc[mask,field])


def main():
    p = pd.read_csv(HERE/"pairs.csv.gz")
    key = ["seed","gamma","depth","step","window"]
    assert len(p)==len(SCENARIOS)*len(SEEDS)*36 and not p.duplicated(["scenario",*key]).any()
    ref=pd.read_csv(HERE.parent/"h3-rv-report-check/window_pairs.csv").rename(
        columns={"rv_minutes":"step","frozen":"fixed"})
    baseline=p[p.scenario=="base"].set_index(key).sort_index()
    ref=ref.set_index(key).sort_index()
    assert baseline.index.equals(ref.index)
    err=(baseline[["fixed","active"]]-ref[["fixed","active"]]).abs().max().max()
    assert err < 1e-13
    assert set(p.scenario) == set(SCENARIOS)
    # Recover the complete family in memory, then export only eligible rows.
    p = pd.concat([p, population_rows()], ignore_index=True)
    p["effect"]=p.active-p.fixed
    w=p.pivot(index=["scenario","step","seed"],columns=["gamma","depth","window"],values="effect")
    def growth(d):
        return w[-1,d,"last"]-w[-1,d,"previous"]
    values=pd.DataFrame({"H1":w[-1,.5,"day"]-w[-1,2.,"day"],
                         "H2":growth(.5)-growth(2.),"H3_rv":w[1,1.,"day"]}).reset_index()
    assert np.isfinite(values[["H1","H2","H3_rv"]]).all().all()
    save(values[values.scenario != DIAGNOSTIC],"seed_contrasts.csv.gz")
    rows=[]
    for (scenario,step), group in values.groupby(["scenario","step"]):
        base=values[(values.scenario=="base")&(values.step==step)].set_index("seed").sort_index()
        g=group.set_index("seed").sort_index()
        assert set(g.index)==set(base.index)==set(SEEDS)
        for h in ("H1","H2","H3"):
            col="H3_rv" if h=="H3" else h
            x,b=g[col].to_numpy(),base[col].to_numpy()
            if h=="H3":
                assert not np.any(x==0) and not np.any(b==0)
                n=int((x<0).sum())
                test=binomtest(n,len(x),.5,alternative="greater").pvalue
                ci=binomtest(n,len(x)).proportion_ci()
                mean=n/len(x);lo,hi=ci.low,ci.high
                gained=int(((b>=0)&(x<0)).sum());lost=int(((b<0)&(x>=0)).sum())
                ch=(gained-lost)/len(x)
                chp=binomtest(gained,gained+lost).pvalue if gained+lost else 1.
                dl,dh=interval((x<0).astype(float)-(b<0).astype(float))
            else:
                n=int((x>0).sum())
                mean=x.mean();lo,hi=interval(x)
                test=ttest_1samp(x,0,alternative="greater").pvalue
                diff=x-b; ch=diff.mean();dl,dh=interval(diff)
                chp=ttest_1samp(diff,0).pvalue if diff.std()>0 else 1.
                gained=lost=np.nan
            rows.append(dict(scenario=scenario,step=step,hypothesis=h,estimate=mean,ci_low=lo,
                ci_high=hi,count_direction=n,p=test,change=ch,change_low=dl,change_high=dh,
                change_p=chp if scenario!="base" else np.nan,gained=gained,lost=lost,
                h3_mean_rv_pp=x.mean() if h=="H3" else np.nan,
                h3_decreases_over_001=int((x<-.01).sum()) if h=="H3" else np.nan))
    result=pd.DataFrame(rows)
    adjust(result,"p");adjust(result,"change_p")
    result = result[result.scenario != DIAGNOSTIC]
    save(result,"summary.csv")
    print("Baseline RV cells validated:",len(ref)*2,"max error",err)
    for step in STEPS:
        sub=result[result.step==step]
        print("Step",step,"supported:",sub.assign(ok=sub.p_holm<.05).groupby("hypothesis").ok.sum().to_dict())
    table=result.pivot(index="scenario",columns=["step","hypothesis"],values="estimate")
    print(table.loc[list(SCENARIOS),[(1,"H1"),(1,"H2"),*((k,"H3") for k in STEPS)]].round(4))

if __name__=="__main__":
    main()
