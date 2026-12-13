# OpenAI Codex (https://openai.com/codex/).
"""Paired current-auction experiments, using the frozen v5 price recursion. OpenAI Codex."""
from pathlib import Path
import sys,json
import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.stats import t,ttest_1samp

HERE=Path(__file__).resolve().parent
SIX=HERE.parents[1]/"hypothesis-checks/six-defense-checks"
sys.path[:0]=list(map(str,[SIX/"01-replay",SIX/"02-short-auction",HERE.parent/"h3-current-auction"]))
from market_observation import SEEDS, SIGMA, ALPHA, REACTION, NEW_REACTION, _tapes, rv
from auction_rule import solve_current_delta
from equilibrium import enumerate_roots
from engine import batch

H=(1,3,5,15)
CAP=100/SIGMA


def path(tapes, sign, h, phase, mode):
    news,clients=tapes
    n=len(news)
    weights=sign*650*np.linspace(.5,1.5,20)/20
    assignment=np.arange(20)%h if phase=="spread" else np.full(20,int(phase))
    units=np.bincount(assignment,weights,minlength=h)
    gap=np.zeros(n)
    var=np.full(n,SIGMA**2)
    trend=np.zeros((n,20))
    returns=np.empty_like(news)
    for d in range(4):
        money=np.zeros(n)
        stock=-ndtr(.5*np.sqrt(390*var))[:,None]*units
        for m in range(390):
            group=m%h
            u=units[group]
            shock=news[:,d,m]
            base=REACTION*gap+NEW_REACTION*shock+(np.tanh(trend).sum(axis=1)+clients[:,d,m])/CAP
            move=base
            if u and mode!="fixed":
                w=np.sqrt(var*(390-m))
                held=stock[:,group]
                if mode=="lag":
                    delta=ndtr(money/w+.5*w)
                elif u>0:
                    move,delta=solve_current_delta(base*CAP,CAP,u,held,money,w)
                else:
                    roots,*_=enumerate_roots(-u/CAP,base-held/CAP,money,w)
                    move=roots[np.arange(n),np.nanargmin(abs(roots),axis=1)]
                    delta=ndtr((money+move)/w+.5*w)
                actual=base+(-u*delta-held)/CAP
                if mode=="current" and np.max(abs(move-actual))>1e-13:
                    raise ValueError("clearing residual")
                move=actual
                stock[:,group]=-u*delta
            returns[:,d,m]=move
            gap+=shock-move
            money+=move
            trend+=ALPHA*(move[:,None]/SIGMA-trend)
            var=np.maximum(.97*var+.03*move**2,(.05*SIGMA)**2)
    return returns


def main():
    tapes=_tapes(SEEDS)
    rows=[]
    errors=[]
    old=pd.read_csv(SIX/"02-short-auction/rv_pairs.csv.gz")
    fixed=path(tapes,1,1,0,"fixed")
    controls={k:rv(fixed,k) for k in H}
    for sign in (-1,1):
        for h in H:
            for phase in [*range(h),*(["spread"] if h>1 else [])]:
                values={}
                for mode in ("current","lag"):
                    r=path(tapes,sign,h,phase,mode)
                    if phase==0 and sign==1:
                        ref=batch(SEEDS[:4],{},1,h,650,mode)
                        errors.append(np.max(abs(r[:4,1:]-ref)))
                        assert errors[-1]<1e-10
                    values[mode]={k:rv(r,k) for k in H}
                    if sign==-1 and h==1:
                        label="previous" if mode=="current" else "lag"
                        ref=old.query("depth==1 and path==@label and window=='day' and step==1").sort_values("seed")
                        np.testing.assert_allclose(values[mode][1],ref.rv,atol=1e-9,rtol=0)
                for k in H:
                    rows.append(pd.DataFrame(dict(seed=SEEDS,gamma=sign,hedge=h,phase=str(phase),rv=k,
                        current=values["current"][k],lag=values["lag"][k],fixed=controls[k])))
    data=pd.concat(rows,ignore_index=True)
    data.to_csv(HERE/"pairs.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    pooled=data[data.phase!="spread"].groupby(["seed","gamma","hedge","rv"],as_index=False)[["current","lag","fixed"]].mean().assign(phase="pooled")
    summary=[]
    primary=[]
    for (g,h,k,p),cell in pd.concat([data,pooled]).groupby(["gamma","hedge","rv","phase"]):
        cell=cell.sort_values("seed")
        for a,b in [("current","fixed"),("current","lag"),("lag","fixed")]:
            summary.append(dict(gamma=g,h=h,k=k,phase=p,contrast=a+"-"+b,**stats(cell[a]-cell[b])))
        if p=="pooled" and h>1 and k in (1,5):
            ref=pooled.query("gamma==@g and hedge==1 and rv==@k").sort_values("seed")
            diff=cell.current.to_numpy()-ref.current.to_numpy()
            primary.append(dict(gamma=g,h=h,k=k,**stats(diff),p=ttest_1samp(diff,0).pvalue))
    df=pd.DataFrame(primary).sort_values("p")
    df["p_holm"]=np.minimum(1,np.maximum.accumulate(df.p.to_numpy()*np.arange(len(df),0,-1)))
    df.to_csv(HERE/"direct.csv",index=False)
    pd.DataFrame(summary).to_csv(HERE/"summary.csv",index=False)
    (HERE/"audit.json").write_text(json.dumps(dict(rows=len(data),seeds=len(SEEDS),max_long_reference_error=max(errors),short_reference_seeds=256),indent=2))


def stats(x):
    x=np.asarray(x)
    assert len(x)==256 and np.isfinite(x).all()
    m=x.mean()
    radius=t.ppf(.975,255)*x.std(ddof=1)/16
    return dict(mean=m,lo=m-radius,hi=m+radius,lower=sum(x<0),higher=sum(x>0),
                lower_001=sum(x<-.01),higher_001=sum(x>.01))


if __name__=="__main__":
    main()
