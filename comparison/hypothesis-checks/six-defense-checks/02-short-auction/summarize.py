# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Inference across whole independent seed, after the actual-bid comparisons."""
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta,t

HERE=Path(__file__).resolve().parent
DEPTHS=(.5,1.,2.)


def point(x):
    x=np.asarray(x)
    centre=x.mean()
    radius=t.ppf(.975,len(x)-1)*x.std(ddof=1)/np.sqrt(len(x))
    return dict(n=len(x),mean=centre,lo95=centre-radius,hi95=centre+radius,
                lower=int((x<0).sum()),higher=int((x>0).sum()),
                equal=int((x==0).sum()),lower_001=int((x<-.01).sum()),higher_001=int((x>.01).sum()))


def frequencies(pairs, events):
    rows=[]
    base=pairs[pairs.window.eq("all")]
    rng=np.random.default_rng(973615839)
    # 20,000 cluster draws. Keep the three depths together, sharing each seed index.
    draws=rng.multinomial(256,[1/256]*256,size=20000)
    for rule in ("lag","previous","anchor"):
        frame=base[base.path.eq(rule)].sort_values(["seed","depth"])
        m=frame.pivot(index="seed",columns="depth",values="multiple").to_numpy()/1170
        assert m.shape==(256,3)
        centre=m.mean(axis=0)
        se=m.std(axis=0,ddof=1)/np.sqrt(len(m))
        delta=draws@ m/len(m)-centre[None,:]
        student=np.divide(delta,se[None,:],out=np.zeros_like(delta),where=se[None,:]>0)
        critical=np.quantile(np.max(np.abs(student),axis=1),.95,method="higher")
        for j,d in enumerate(DEPTHS):
            sub=frame[frame.depth.eq(d)]
            sublast=pairs.query("window=='last60' and path==@rule and depth==@d")
            ev=events.query("path==@rule and depth==@d")
            n=len(m); count=(m[:,j]>0).sum()
            # Finite-sample simultaneous coverage even if all paths are unambiguous.
            # Three Hoeffding bands for minute rates and three exact CP intervals
            # for any-event rates share alpha (.05/6 each). P(any)/1170 <= E(rate) <= P(any).
            alpha=.05/6
            radius=np.sqrt(np.log(2/alpha)/(2*n))
            path_lo=beta.ppf(alpha/2,count,n-count+1) if count else 0.
            path_hi=beta.ppf(1-alpha/2,count+1,n-count) if count<n else 1.
            exact_lo=max(0.,centre[j]-radius,path_lo/1170)
            exact_hi=min(1.,centre[j]+radius,path_hi)
            # Equality plateau at zero cannot be inferred from a degenerate bootstrap.
            bootlo=max(0.,centre[j]-critical*se[j]) if se[j] else exact_lo
            boothi=min(1.,centre[j]+critical*se[j]) if se[j] else exact_hi
            rows.append(dict(path=rule,depth=d,total=int(sub.auctions.sum()),
                global_nonmonotone=int(sub.nonmonotone.sum()),multiple=int(sub.multiple.sum()),
                last60_multiple=int(sublast.multiple.sum()),tangencies=int(sub.tangencies.sum()),
                different_selection_on_same_state=int(sub.selectors_differ.sum()),
                paths_with_events=count,any_path_pct=100*count/n,any_path_lo=100*path_lo,
                any_path_hi=100*path_hi,minute_rate_pct=100*centre[j],bootstrap_lo=100*bootlo,
                bootstrap_hi=100*boothi,conservative_lo=100*exact_lo,conservative_hi=100*exact_hi,
                median_log_span_bp=ev.log_span_bp.median(),max_log_span_bp=ev.log_span_bp.max(),
                earliest_minutes_to_expiry=ev.remaining.max(),latest_minutes_to_expiry=ev.remaining.min()))
    return pd.DataFrame(rows)


def main():
    root=pd.read_csv(HERE/"root_pairs.csv.gz")
    events=pd.read_csv(HERE/"ambiguous.csv.gz")
    assert len(events)==root.query("window=='all'").multiple.sum()
    assert len(root)==3*3*3*256
    counts=frequencies(root,events)
    counts.to_csv(HERE/"frequency.csv",index=False)
    pairs=pd.read_csv(HERE/"rv_pairs.csv.gz")
    assert len(pairs)==3*4*2*3*256 and np.isfinite(pairs.rv).all()
    by_state=pairs.pivot(index=["depth","step","seed","window"],columns="path",values="rv")
    all_means=[]
    for (depth,step), vals in by_state.groupby(["depth","step"]):
        day=vals.xs("day",level="window")
        for b,a in combinations(("fixed","lag","previous","anchor"),2):
            all_means.append(dict(depth=depth,step=step,first=a,second=b,**point(day[a]-day[b])))
    pd.DataFrame(all_means).to_csv(HERE/"rv_contrasts.csv",index=False)
    hs=[]
    for step,vals in by_state.groupby("step"):
        for name in ("lag","previous","anchor"):
            e=vals[name]-vals.fixed
            ds=e.xs(.5,level="depth")-e.xs(2.,level="depth")
            hs.extend([dict(rule=name,step=step,contrast="H1",**point(ds.xs("day",level="window"))),
                       dict(rule=name,step=step,contrast="H2",
                            **point(ds.xs("last",level="window")-ds.xs("prev",level="window")))])
    pd.DataFrame(hs).to_csv(HERE/"h1_h2_descriptive.csv",index=False)
    print(counts.to_string(index=False))


if __name__=="__main__":
    main()
