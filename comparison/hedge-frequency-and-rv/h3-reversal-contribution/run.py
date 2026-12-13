# OpenAI Codex (https://openai.com/codex/).
"""Reversal attribution on baseline v5. Prepared with OpenAI Codex."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.special import ndtr

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/"hypothesis-checks/six-defense-checks/01-replay"),str(HERE.parent/"h3-current-auction")]
from market_observation import SIGMA,REACTION,NEW_REACTION,ALPHA,_tapes,rv
from auction_rule import solve_current_delta
from engine import batch

SEEDS=tuple(range(98371000,98371256))
CAP=100/SIGMA


def simulate(tapes,mode):
    news,clients=tapes
    n=len(news)
    gap=np.zeros(n)
    var=np.full(n,SIGMA**2)
    trend=np.zeros((n,20))
    moves=np.empty_like(news)
    rest=np.empty_like(news)
    events=np.zeros(news.shape,bool)
    reversals=events.copy()
    for d in range(4):
        money=np.zeros(n)
        held=-650*ndtr(.5*np.sqrt(390*var))
        prev=np.zeros(n)
        for m in range(390):
            shock=news[:,d,m]
            u=REACTION*gap+NEW_REACTION*shock+(np.tanh(trend).sum(axis=1)+clients[:,d,m])/CAP
            w=np.sqrt(var*(390-m))
            q=-650*ndtr(money/w+.5*w)-held
            reversal=prev*u<0
            event=reversal & (q*u>0) & (abs(q)>1e-9)
            if mode=="fixed":
                q.fill(0)
            elif mode!="lag":
                _,delta=solve_current_delta(u*CAP,CAP,650,held,money,w)
                use=np.ones(n,bool) if mode=="current" else (event if mode=="event" else ~event)
                q=np.where(use,-650*delta-held,q)
            r=u+q/CAP
            held+=q
            money+=r
            gap+=shock-r
            trend+=ALPHA*(r[:,None]/SIGMA-trend)
            var=np.maximum(.97*var+.03*r**2,(.05*SIGMA)**2)
            prev=r
            moves[:,d,m],rest[:,d,m]=r,u
            events[:,d,m],reversals[:,d,m]=event,reversal
    return moves,rest,events,reversals


def main():
    data=_tapes(SEEDS)
    cols={}
    for mode in ("fixed","lag","event","other","current"):
        moves,u,mask,rev=simulate(data,mode)
        for step in (1,5):
            cols[f"{mode}{step}"]=rv(moves,step)
        if mode in ("fixed","lag","current"):
            ref=batch(SEEDS[:4],{},1,1,650,mode)
            np.testing.assert_allclose(moves[:4,1:],ref,atol=1e-10,rtol=0)
        if mode=="fixed":
            f=moves[:,1:].copy()
        if mode=="lag":
            r=moves[:,1:]; u=u[:,1:]; mask=mask[:,1:]; h=r-u
            den=(np.linalg.norm(r,axis=2)+np.linalg.norm(f,axis=2))/100
            def component(x):
                return (x.sum(axis=2)/den).mean(axis=1)
            for label,selected in (("event",mask),("other",~mask)):
                cols["cross_"+label]=component(2*u*h*selected)
                cols["square_"+label]=component(h*h*selected)
            cols["path"]=component(u*u-f*f)
            cols["event_direct"]=cols["cross_event"]+cols["square_event"]
            cols["event_count"]=mask.sum(axis=(1,2))
            cols["reversal_count"]=rev[:,1:].sum(axis=(1,2))
            reconstructed=sum(cols[k] for k in ("event_direct","cross_other","square_other","path"))
            np.testing.assert_allclose(reconstructed,cols["lag1"]-cols["fixed1"],atol=1e-12)
    for k in ("1","5"):
        lag,e,n,c=[cols[m+k] for m in ("lag","event","other","current")]
        cols["gap"+k]=lag-c
        cols["first"+k]=lag-e
        cols["last"+k]=n-c
        cols["attributed"+k]=(lag-e+n-c)/2
        cols["other_attributed"+k]=(lag-n+e-c)/2
        np.testing.assert_allclose(cols["attributed"+k]+cols["other_attributed"+k],lag-c,atol=1e-12)
    pairs=pd.DataFrame(cols,index=pd.Index(SEEDS,name="seed"))
    pairs.to_csv(HERE/"pairs.csv")
    draws=np.random.default_rng(20261203).integers(256,size=(10000,256))
    rows=[]
    def record(name,num,den):
        vals=num[draws].mean(axis=1)/den[draws].mean(axis=1)
        lo,hi=np.quantile(vals,[.025,.975])
        rows.append(dict(metric=name,mean=num.mean()/den.mean(),lo=lo,hi=hi))
    for name,x in cols.items():
        record(name,x,np.ones(256))
    for k in ("1","5"):
        record("share"+k,cols["attributed"+k],cols["gap"+k])
        record("lag_minus_fixed"+k,cols["lag"+k]-cols["fixed"+k],np.ones(256))
    record("frequency",cols["event_count"],np.full(256,389*3))
    record("given_reversal",cols["event_count"],cols["reversal_count"])
    pd.DataFrame(rows).to_csv(HERE/"summary.csv",index=False)


if __name__=="__main__":
    main()
