# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Summaries from the per-seed panels only; Holm within the predeclared families."""
from functools import lru_cache
import json
import numpy as np
import pandas as pd
from scipy.stats import binomtest, ttest_1samp

from paths import COMP, HERE, SEEDS, STEPS
from inference import holm, mean_interval
from holm_history import DIAGNOSTIC, calibration_panel


@lru_cache(maxsize=None)
def sign_p(wins,n,side):
    return binomtest(wins,n,.5,alternative=side).pvalue if n else 1.


def adjust(frame,groups):
    frame["p_holm"] = frame.groupby(groups)["p"].transform(lambda s: holm(s.to_numpy()))
    return frame


def counts(x):
    return dict(lower=int((x<0).sum()),higher=int((x>0).sum()),
                lower_001=int((x<-.01).sum()),higher_001=int((x>.01).sum()))


def describe(x):
    mean,lo,hi = mean_interval(x)
    return dict(mean_pp=mean,ci_low=lo,ci_high=hi,**counts(x))


def contrasts(values):
    # effect[market, step, window, seed]
    e = values[:,:,:,1]-values[:,:,:,0]
    D = e[0]-e[1]
    return {"H1":D[:,0],"H2":D[:,2]-D[:,1],"H3":e[2,:,0]}


def primary():
    rows, series = [], {}
    for label in ("v5","q2","intraday","shuffled"):
        with np.load(HERE/f"primary_{label}.npz") as p:
            np.testing.assert_array_equal(p["seeds"],SEEDS)
            cases = dict(zip(p["cases"],p["rv"],strict=True))
            assert DIAGNOSTIC not in cases
            if label in ("v5", "q2"):
                cases[DIAGNOSTIC] = calibration_panel(label)
            for case,values in cases.items():
                assert np.isfinite(values).all()
                for h,arr in contrasts(values).items():
                    for k,x in zip(STEPS,arr,strict=True):
                        series[label,case,h,k]=x
                        obs = describe(x)
                        n = obs["higher"]+obs["lower"]
                        if h=="H3":
                            win=obs["lower"]
                            ci=binomtest(win,n).proportion_ci(.95)
                            estimate,lo,hi,pval=win/n,ci.low,ci.high,sign_p(win,n,"greater")
                        else:
                            estimate,lo,hi=mean_interval(x)
                            pval=ttest_1samp(x,0,alternative="greater").pvalue
                        family="primary" if case=="base" else "stress"
                        rows.append(dict(model=label,case=case,family=family,step=k,hypothesis=h,
                                         estimate=estimate,estimate_lo=lo,estimate_hi=hi,p=pval,**obs))
    summary=adjust(pd.DataFrame(rows),["model","family"])
    summary = summary[summary.case != DIAGNOSTIC]
    summary.to_csv(HERE/"hypotheses.csv",index=False)
    changes=[]
    for old,new in (("v5","q2"),("q2","intraday"),("shuffled","intraday")):
        for (model,case,h,k),x in series.items():
            if model!=new:
                continue
            before=series[old,case,h,k]
            delta=x-before
            if h=="H3":
                y=(x<0).astype(float)-(before<0)
                gained,lost=int((y>0).sum()),int((y<0).sum())
                pval=sign_p(gained,gained+lost,"two-sided")
            else:
                y=delta
                pval=ttest_1samp(y,0).pvalue
                gained=lost=None
            mean,lo,hi=mean_interval(y)
            changes.append(dict(old=old,new=new,case=case,step=k,hypothesis=h,
                                family="primary" if case=="base" else "stress",
                                change=mean,lo=lo,hi=hi,gained=gained,lost=lost,p=pval,**describe(delta)))
    changes = adjust(pd.DataFrame(changes),["old","new","family"])
    changes[changes.case != DIAGNOSTIC].to_csv(HERE/"paired_changes.csv",index=False)
    # Reproduce the 18 eligible population configurations and all 4 RV steps from the archived v5.
    old=pd.read_csv(COMP/"hypothesis-checks/agent-population-behavior/summary.csv")
    merged=old.merge(summary.query('model=="v5"'),left_on=["scenario","step","hypothesis"],
                     right_on=["case","step","hypothesis"],validate="one_to_one")
    assert len(merged)==18*4*3
    np.testing.assert_allclose(merged.estimate_x,merged.estimate_y,rtol=0,atol=2e-9)


def grid():
    effects,direct,rules = [],[],[]
    for label in ("v5","q2"):
        with np.load(HERE/f"grid_{label}.npz") as panel:
            np.testing.assert_array_equal(panel["seeds"],SEEDS)
            for d,g in zip(panel["depths"],panel["rv"],strict=True):
                assert np.isfinite(g).all()
                for i,rule in enumerate(panel["rules"]):
                    for j,h in enumerate(STEPS,1):
                        for v,k in enumerate(STEPS):
                            eff = g[i,j,v]-g[i,0,v]
                            effects.append(dict(model=label,depth=d,rule=rule,units=650,hedge=h,
                                                rv_step=k,**describe(eff)))
                            if rule=="positive_current":
                                rules.append(dict(model=label,depth=d,hedge=h,rv_step=k,
                                                  **describe(g[i,j,v]-g[1,j,v])))
                            if h==3:
                                continue
                            diff=g[i,2,v]-g[i,j,v]
                            obs=describe(diff)
                            p=sign_p(obs["lower"],obs["lower"]+obs["higher"],"two-sided")
                            direct.append(dict(model=label,depth=d,rule=rule,rv_step=k,
                                               alternative=h,p=p,**obs))
            for k,x in zip(STEPS,panel["rare_large"][1]-panel["rare_large"][0],strict=True):
                effects.append(dict(model=label,depth=1.,rule="positive_current",units=1300,hedge=15,
                                    rv_step=k,**describe(x)))
    df=adjust(pd.DataFrame(direct),["model"])
    df["direction"]=np.where(df.p_holm>=.05,"uncertain",np.where(df.lower>df.higher,"3","other"))
    df.to_csv(HERE/"schedule_direct.csv",index=False)
    keys=["model","depth","rule","rv_step"]
    def choice(values):
        return "3" if (values=="3").all() else ("other" if (values=="other").any() else "uncertain")
    df.groupby(keys).direction.agg(choice).to_csv(HERE/"schedule_winners.csv")
    fx=pd.DataFrame(effects)
    fx.to_csv(HERE/"schedule_vs_fixed.csv",index=False)
    pd.DataFrame(rules).to_csv(HERE/"current_minus_lag.csv",index=False)
    # Compare full archived positive current effects, including the rare large portfolio.
    archive=pd.read_csv(COMP/"hedge-frequency-and-rv/h3-current-auction-stress/summary.csv")
    ref=archive.query('scenario=="base" and window=="day" and clock=="phase_mean" and contrast=="current-fixed"')
    m=fx.query('model=="v5" and rule=="positive_current" and units==650').merge(ref,
            left_on=["depth","units","hedge","rv_step"],right_on=["depth","units","hedge","rv_minutes"],
            validate="one_to_one")
    assert len(m)==10*4*4
    np.testing.assert_allclose(m.mean_pp_x,m.mean_pp_y,atol=2e-9,rtol=0)
    np.testing.assert_array_equal(m.lower,m.wins)


def check_archive():
    archive = pd.read_csv(COMP/"hypothesis-checks/h3-rv-report-check/window_pairs.csv")
    primary_max = 0.
    with np.load(HERE/"primary_v5.npz") as panel:
        base = panel["rv"][list(panel["cases"]).index("base")]
        for i,(sign,depth) in enumerate(panel["markets"]):
            for j,k in enumerate(panel["rv_steps"]):
                for w,window in enumerate(panel["windows"]):
                    block = archive[(archive.gamma==sign)&(archive.depth==depth)&
                                    (archive.rv_minutes==k)&(archive.window==window)].set_index("seed")
                    ref = block.loc[list(SEEDS),["frozen","active"]].to_numpy().T
                    primary_max = max(primary_max,float(np.max(np.abs(base[i,j,w]-ref))))
    raw = pd.read_csv(COMP/"hedge-frequency-and-rv/h3-schedule-grid-replication/pairs.csv")
    raw = raw[raw.clock=="pooled"]
    grid_max = 0.
    with np.load(HERE/"grid_v5.npz") as panel:
        values = panel["rv"]
        for d,depth in enumerate(panel["depths"]):
            for i,sign in enumerate((-1,1)):
                for j,k in enumerate(panel["rv_steps"]):
                    block = raw[(raw.gamma==sign)&(raw.depth==depth)&(raw.rv_minutes==k)].set_index("seed")
                    ref = block.loc[list(SEEDS),["rv_frozen","rv_1","rv_3","rv_5","rv_15"]].to_numpy().T
                    grid_max = max(grid_max,float(np.max(np.abs(values[d,i,:,j]-ref))))
    if max(grid_max,primary_max)>2e-8:
        raise ArithmeticError((grid_max,primary_max))
    (HERE/"archive_check.json").write_text(json.dumps(dict(primary_values=18432,primary_max_pp=primary_max,
                schedule_values=102400,schedule_max_pp=grid_max),indent=2)+"\n")


def summarize():
    primary()
    grid()
    check_archive()


if __name__=="__main__":
    summarize()
