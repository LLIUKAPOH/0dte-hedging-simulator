# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""One-minute limit orders in the frozen v5 dealer experiment."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.stats import binomtest, ttest_1samp

HERE = Path(__file__).resolve().parent
COMP = HERE.parents[2]
sys.path.insert(0,str(COMP/"hypothesis-checks/spy-recalibrated"))
from paths import BASE, FIT, RESPONSE, STEPS, engine, mean_session_rv
from inference import holm, mean_interval

SEEDS = tuple(range(96310000,96310256))
SIGMA = BASE["minute_sigma"]
SLOPE_WEIGHTS = np.linspace(.7,1.3,40)
REACTION = np.average(np.linspace(.55,.95,40),weights=SLOPE_WEIGHTS)
NEWS_WEIGHT = REACTION+(1-REACTION)*RESPONSE
WINDOWS = {"day":slice(None),"previous":slice(270,330),"last":slice(330,390)}
REGIMES = {"baseline":(0.,np.inf),"spread":(.15,np.inf),"limit":(0.,1.),"both":(.15,1.)}


def current_full(b, impact, held, money, w):
    # Bracket from delta in [0,1]. Only called with strictly positive signed units.
    hi = b-held
    lo = hi-impact
    upper = hi.copy()
    for _ in range(40):
        x = .5*(lo+hi)
        residual = x-upper+impact*ndtr((money+x)/w+.5*w)
        pos = residual>0
        hi,lo = np.where(pos,x,hi),np.where(pos,lo,x)
    return .5*(lo+hi)


def simulate(seeds, depth, units, active, current, halfspread, collar):
    news,clients = engine._tapes(seeds)
    n=len(seeds)
    inverse=SIGMA/(100*depth)
    spread,limit = halfspread*SIGMA,collar*SIGMA
    log_s=np.full(n,np.log(100.))
    fund=log_s.copy()
    variance=np.full(n,SIGMA**2)
    alpha=2/(1+np.linspace(3,30,20))
    trends=np.zeros((n,20))
    out=np.empty((n,3,390))
    diagnostics=np.zeros((n,6))
    for day in range(4):
        strike=log_s.copy()
        held=-units*ndtr(.5*np.sqrt(390*variance))
        for m in range(390):
            shock=news[:,day,m]
            b=REACTION*(fund-log_s)+NEWS_WEIGHT*shock+inverse*(clients[:,day,m]+np.tanh(trends).sum(axis=1))
            move=b
            if active:
                w=np.sqrt(variance*(390-m))
                money=log_s-strike
                intended=-units*ndtr(money/w+.5*w)-held
                full=current_full(b,units*inverse,held*inverse,money,w) if current else b+inverse*intended
                if np.isfinite(limit):
                    upper=np.maximum(limit-spread-b,0.)
                    lower=-np.maximum(limit-spread+b,0.)
                    move=b+np.clip(full-b,lower,upper)
                else:
                    move=full
                if current:
                    intended=-units*ndtr((money+move)/w+.5*w)-held
                fill=(move-b)/inverse
                if np.any(np.abs(fill)>np.abs(intended)+1e-7) or np.any(fill*intended < -1e-10):
                    raise ArithmeticError("Dealer traded beyond desired size or in wrong direction")
                if np.any(np.where(fill>1e-7,move+spread,np.where(fill < -1e-7,-move+spread,0))>limit+1e-12):
                    raise ArithmeticError("Limit violation")
                if np.isfinite(limit):
                    # Rationed positive fills must clear exactly at the dealer's price limit.
                    shortfall=np.abs(intended)-np.abs(fill)>1e-6
                    execution_move=np.sign(intended)*move+spread
                    if np.any(shortfall & (execution_move<limit-1e-12)):
                        raise ArithmeticError("Unfilled volume with room inside the price limit")
                # Net orders of all nondealer participants at the mark equal (b-move)/inverse.
                np.testing.assert_allclose(move,b+fill*inverse,rtol=0,atol=1e-15)
                held+=fill
                if day:
                    requested=np.abs(intended)>1e-6
                    size=np.abs(fill)
                    diagnostics[:,0]+=np.abs(intended)
                    diagnostics[:,1]+=size
                    diagnostics[:,2]+=requested
                    diagnostics[:,3]+=requested & (size<=1e-6)
                    diagnostics[:,4]+=requested & (size>1e-6) & (size<np.abs(intended)-1e-6)
                    diagnostics[:,5]+=size*np.exp(log_s+move)*np.abs(np.expm1(np.sign(fill)*spread))
            fund+=shock
            log_s+=move
            trends+=alpha*(move[:,None]/SIGMA-trends)
            variance=np.maximum(.97*variance+.03*move**2,(.05*SIGMA)**2)
            if day:
                out[:,day-1,m]=move
    return out,diagnostics


def verify():
    from market import simulate_batch
    seeds=(20261122,20261123,20261124)
    fit,model,response=engine.fitted()
    checks=[]
    for sign,d,active,current in ((-1,.5,True,False),(-1,2.,True,False),(1,1.,True,False),
                                 (1,1.,False,False),(1,1.,True,True)):
        ours,_=simulate(seeds,d,sign*650,active,current,0.,np.inf)
        if current:
            ref=engine.batch(seeds,{},d,1,650,"current")
        else:
            ref=simulate_batch(seeds,d,sign,active,fit["minute_sigma"],seasonality=fit["seasonality"],
                               volatility_model=model,news_pass=response)["returns"]
        error=np.max(np.abs(ours-ref))
        assert error<2e-11,(sign,d,error)
        checks.append(dict(sign=sign,depth=d,active=active,current=current,max_log_return_error=error))
    pd.DataFrame(checks).to_csv(HERE/"verification.csv",index=False)


def run():
    verify()
    rows=[]
    fills=[]
    for d,u,rules in ((.5,-650,("lag",)),(2.,-650,("lag",)),(1.,650,("lag","current"))):
        fixed,_=simulate(SEEDS,d,u,False,False,0.,np.inf)
        for rule in rules:
            baseline=None
            for name,(s,L) in REGIMES.items():
                path,diag=simulate(SEEDS,d,u,True,rule=="current",s,L)
                if name=="baseline":
                    baseline=path.copy()
                if name=="spread":
                    np.testing.assert_array_equal(path,baseline)
                for i,seed in enumerate(SEEDS):
                    fills.append((seed,d,rule,name,*diag[i]))
                for window,sl in WINDOWS.items():
                    for k in STEPS:
                        a,b=[np.mean([mean_session_rv(x[...,sl],k,j,"full") for j in range(k)],axis=0)
                             for x in (fixed,path)]
                        rows.extend((seed,d,rule,name,window,k,av,bv) for seed,av,bv in zip(SEEDS,a,b,strict=True))
    p=pd.DataFrame(rows,columns="seed depth rule regime window step fixed active".split())
    p.to_csv(HERE/"pairs.csv.gz",index=False)
    df=pd.DataFrame(fills,columns="seed depth rule regime requested filled orders zero partial spread_cost".split())
    df.to_csv(HERE/"fills.csv.gz",index=False)
    grouped=df.groupby(["depth","rule","regime"]).sum(numeric_only=True)
    grouped.assign(fill_fraction=grouped.filled/grouped.requested,zero_fraction=grouped.zero/grouped.orders,
                   partial_fraction=grouped.partial/grouped.orders,mean_day_cost=grouped.spread_cost/(3*len(SEEDS))
                   )[["fill_fraction","zero_fraction","partial_fraction","mean_day_cost"]].to_csv(HERE/"fills_summary.csv")
    p["effect"]=p.active-p.fixed
    matrix=p.pivot(index="seed",columns=["regime","step","rule","depth","window"],values="effect").sort_index(axis=1)
    summaries=[]
    for arm in REGIMES:
        for k in STEPS:
            a=matrix[arm,k,"lag"]
            vals={"H1":a[.5,"day"]-a[2.,"day"],
                  "H2":(a[.5,"last"]-a[.5,"previous"])-(a[2.,"last"]-a[2.,"previous"]),
                  "H3_lag":a[1.,"day"],"H3_current":matrix[arm,k,"current",1.,"day"]}
            for h,x in vals.items():
                mean,lo,hi=mean_interval(x)
                wins=int((x<0).sum())
                pval=(binomtest(wins,int((x!=0).sum()),alternative="greater").pvalue if h.startswith("H3")
                      else ttest_1samp(x,0.,alternative="greater").pvalue)
                interval=binomtest(wins,int((x!=0).sum())).proportion_ci(.95) if h.startswith("H3") else None
                summaries.append(dict(prob_lo=interval.low if interval else None,
                                      prob_hi=interval.high if interval else None,regime=arm,step=k,hypothesis=h,mean_pp=mean,lo95_pp=lo,hi95_pp=hi,
                                      lower=wins,higher=int((x>0).sum()),lower_001=int((x<-.01).sum()),
                                      higher_001=int((x>.01).sum()),p=pval))
    table=pd.DataFrame(summaries)
    table["p_holm"]=holm(table.p)
    table.to_csv(HERE/"hypotheses.csv",index=False)
    def gap(arm):
        return matrix[arm,1,"current",1.,"day"]-matrix[arm,1,"lag",1.,"day"]
    shift=gap("both")-gap("baseline")
    mean,lo,hi=mean_interval(shift)
    pd.DataFrame([dict(test="execution_rule_gap_change",n=len(shift),mean_pp=mean,lo=lo,hi=hi,
                       p=ttest_1samp(shift,0.).pvalue)]).to_csv(HERE/"primary.csv",index=False)


if __name__=="__main__":
    run()
