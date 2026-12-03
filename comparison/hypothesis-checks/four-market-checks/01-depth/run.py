# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Baseline v5 with a temporary reduction in the aggregate liquidity supply slope."""
import json
from pathlib import Path
import sys
from types import FunctionType

import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.stats import ttest_1samp

HERE = Path(__file__).resolve().parent
COMP = HERE.parents[2]
sys.path[:0] = [str(COMP.parent / "v5"), str(COMP/"hedge-frequency-and-rv/h3-current-auction-stress"),
                str(COMP/"hedge-frequency-and-rv/h3-clock-checks")]
from engine import _tapes
from phase_replication import mean_session_rv
from settings import fitted
from market import simulate_batch
from inference import holm, mean_interval, paired_mean_test, sign_test

FIT, MODEL, RESPONSE = fitted()
SIGMA = FIT["minute_sigma"]
SEEDS = tuple(range(96310000,96310256))
MARKETS = ((-1,.5),(-1,2.),(1,1.),(-1,1.))
STEPS = (1,3,5,15)
WINDOWS = (slice(None),slice(270,330),slice(330,390))
LENGTH = 5


def activate(m, previous, stop):
    if 1 <= m%30 <= 30-LENGTH:
        start = (m>stop) & (np.abs(previous)>2*SIGMA)
        stop[start] = m+LENGTH
    return m < stop


def simulate(data, depth, units, mask=None, endogenous=False):
    news, clients = data
    n,days,minutes = news.shape
    a = np.average(np.linspace(.55,.95,40), weights=np.linspace(.7,1.3,40))
    b = a + (1-a)*RESPONSE
    alpha = 2/(1+np.linspace(3,30,20))
    gap = np.zeros(n)
    variance = np.full(n,SIGMA**2)
    trends = np.zeros((n,20))
    result = np.empty_like(news)
    thin = np.zeros(news.shape,dtype=bool)
    for day in range(days):
        moneyness = np.zeros(n)
        prev_delta = ndtr(.5*np.sqrt(390*variance))
        stop = np.full(n,-1)
        previous = np.zeros(n)
        for m in range(minutes):
            if endogenous:
                thin[:,day,m] = activate(m,previous,stop)
            elif mask is not None:
                thin[:,day,m] = mask[:,day,m]
            inv_slope = (SIGMA/(100*depth))*(1+thin[:,day,m].astype(float))
            w = np.sqrt(variance*(390-m))
            delta = ndtr(moneyness/w+.5*w)
            hedge = units*(prev_delta-delta)
            noise = news[:,day,m]
            flow = np.tanh(trends).sum(axis=1) + clients[:,day,m] + hedge
            move = a*gap + b*noise + inv_slope*flow
            gap += noise-move
            moneyness += move
            trends += alpha*(move[:,None]/SIGMA-trends)
            variance = np.maximum(.97*variance+.03*move**2, (.05*SIGMA)**2)
            result[:,day,m] = move
            prev_delta, previous = delta,move
    return result,thin


def reference_calendar(reference):
    mask = np.zeros(reference.shape,bool)
    for day in range(4):
        stop=np.full(len(reference),-1)
        for m in range(1,390):
            mask[:,day,m]=activate(m,reference[:,day,m-1],stop)
    return mask


def random_calendar(reference,seeds,rep):
    chunks=reference.reshape(len(seeds),4,13,30)
    result=np.zeros_like(chunks)
    for i,seed in enumerate(seeds):
        rng=np.random.default_rng(np.random.SeedSequence(seed,spawn_key=(953,rep)))
        for day in range(4):
            for block in range(13):
                occupied=int(chunks[i,day,block].sum())
                assert occupied%LENGTH==0
                count=occupied//LENGTH
                if count:
                    # Subtract five additional positions per previous episode after
                    # sampling distinct ordered starts, to enforce one idle auction.
                    allowed=30-LENGTH - LENGTH*(count-1)
                    starts=np.sort(rng.choice(allowed,size=count,replace=False))+1+LENGTH*np.arange(count)
                    for start in starts:
                        result[i,day,block,start:start+LENGTH]=True
    np.testing.assert_array_equal(result.sum(axis=-1),chunks.sum(axis=-1))
    starts_count=(result & ~np.roll(result,1,axis=-1)).sum(axis=-1)
    np.testing.assert_array_equal(starts_count*LENGTH,chunks.sum(axis=-1))
    return result.reshape(reference.shape)


def price_ratio_displacement(active,fixed):
    log_ratio = np.cumsum((active-fixed).reshape(len(active),-1),axis=1).reshape(active.shape)
    return np.abs(100*np.expm1(log_ratio[:,1:])).mean(axis=(1,2))


def metrics(data,mode,mask=None):
    n=len(data[0])
    rv=np.empty((4,4,3,2,n))
    dispersion=np.empty((4,n))
    percentage=np.empty((4,2,n))
    fixed={}
    for i,(sign,depth) in enumerate(MARKETS):
        if depth not in fixed:
            fixed[depth]=simulate(data,depth,0,mask,mode=="endogenous")
        frozen, fixed_thin = fixed[depth]
        active, active_thin = simulate(data,depth,sign*650.,mask,mode=="endogenous")
        dispersion[i]=price_ratio_displacement(active,frozen)
        for h,(moves,thin) in enumerate(((frozen,fixed_thin),(active,active_thin))):
            percentage[i,h]=100*thin[:,1:].mean(axis=(1,2))
            for k,step in enumerate(STEPS):
                for w,window in enumerate(WINDOWS):
                    retained = moves[:,1:,window]
                    rv[i,k,w,h]=np.mean([mean_session_rv(retained,step,phase,"full")
                                          for phase in range(step)],axis=0)
    return rv,dispersion,percentage


def baseline_check():
    small = SEEDS[:5]
    data=_tapes(small)
    worst_r=worst_p=0.
    for sign,d in MARKETS:
        for active in (False,True):
            ref=simulate_batch(small,d,sign,active,SIGMA,seasonality=FIT["seasonality"],
                               volatility_model=MODEL,news_pass=RESPONSE)
            r,_=simulate(data,d,sign*650 if active else 0)
            levels=100*np.exp(np.cumsum(r.reshape(len(r),-1),axis=1)).reshape(r.shape)
            worst_r=max(worst_r,float(np.max(np.abs(r[:,1:]-ref["returns"]))))
            worst_p=max(worst_p,float(np.max(np.abs(levels[:,1:]-ref["prices"]))))
    if worst_r>5e-12 or worst_p>2e-8:
        raise ArithmeticError((worst_r,worst_p))
    return dict(check_seeds=list(small),max_abs_return_error=worst_r,max_abs_price_error=worst_p)


def check_slope_change(data, calendar):
    """Independent order-by-order v5 ledger under the same external depth calendar."""
    seed_count = 5
    mask = calendar[:seed_count]
    subset = tuple(x[:seed_count] for x in data)
    worst = 0.
    for active in (False,True):
        t = 0
        def scaled_clearing(intercept, slopes, market_orders):
            nonlocal t
            day, minute = divmod(t,390)
            t += 1
            scale = 1-.5*mask[:,day,minute,None]
            asks = intercept*scale
            supply = slopes*scale
            move = (asks.sum(axis=1)+market_orders.sum(axis=1))/supply.sum(axis=1)
            orders = np.concatenate((asks-supply*move[:,None],market_orders),axis=1)
            return move,orders
        fn = FunctionType(simulate_batch.__code__,dict(simulate_batch.__globals__,
                          _clearing_orders=scaled_clearing),argdefs=simulate_batch.__defaults__)
        fn.__kwdefaults__ = simulate_batch.__kwdefaults__
        ref = fn(SEEDS[:seed_count],1.,-1,active,SIGMA,seasonality=FIT["seasonality"],
                 volatility_model=MODEL,news_pass=RESPONSE)
        got,_=simulate(subset,1.,-650 if active else 0,mask)
        worst=max(worst,float(np.max(np.abs(got[:,1:]-ref["returns"]))))
        assert t==4*390 and worst<5e-12
    return worst


def run():
    audit=baseline_check()
    data=_tapes(SEEDS)
    ref,_=simulate(data,1,0.)
    calendar=reference_calendar(ref)
    modes=["constant","event","random","endogenous"]
    audit["max_event_return_error"]=check_slope_change(data,calendar)
    groups=[metrics(data,"constant"),metrics(data,"event",calendar)]
    repeats=[metrics(data,"random",random_calendar(calendar,SEEDS,i)) for i in range(4)]
    groups.append(tuple(np.mean(x,axis=0) for x in zip(*repeats,strict=True)))
    groups.append(metrics(data,"endogenous"))
    rv,displacement,exposure=[np.stack(x) for x in zip(*groups,strict=True)]
    np.testing.assert_allclose(exposure[1],exposure[2],atol=1e-13,rtol=0)
    np.savez_compressed(HERE/"pairs.npz",modes=modes,seeds=SEEDS,markets=MARKETS,steps=STEPS,
                        windows=("day","previous","last"),hedges=("fixed","dynamic"),rv=rv,
                        displacement=displacement,thin_pct=exposure,reference_calendar=calendar)
    audit.update(n=len(SEEDS),episode_length=LENGTH,thinned_depth_factor=.5,random_placements=4,
                 max_occupancy_error_minutes=0,mean_event_exposure_pct=float(exposure[1].mean()))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n")
    summarize(modes,rv,displacement,exposure)


def summarize(modes,rv,displacement,exposure):
    change=rv[:,:,:,:,1]-rv[:,:,:,:,0]
    endpoints={"abs_price_distance_pct":displacement[:,3],"hedge_rv_increment_pp":change[:,3,0,0]}
    main=[]; detail=[]; secondary=[]
    for endpoint,values in endpoints.items():
        for comp in ("constant","random"):
            delta=values[1]-values[modes.index(comp)]
            mean,lo,hi=mean_interval(delta)
            boot=paired_mean_test(delta)["bootstrap_ci95"]
            main.append(dict(endpoint=endpoint,comparison="event-"+comp,n=len(SEEDS),mean=mean,ci_low=lo,
                             ci_high=hi,boot_low=boot[0],boot_high=boot[1],positive=int((delta>0).sum()),
                             negative=int((delta<0).sum()),p=ttest_1samp(delta,0).pvalue))
    for row,adjusted in zip(main,holm([r["p"] for r in main]),strict=True):
        row["p_holm4"]=adjusted
    pd.DataFrame(main).to_csv(HERE/"primary.csv",index=False)
    for i,mode in enumerate(modes):
        for m,(sign,d) in enumerate(MARKETS):
            detail.append(dict(mode=mode,gamma=sign,depth=d,
                               fixed_thin_pct=exposure[i,m,0].mean(),active_thin_pct=exposure[i,m,1].mean(),
                               abs_price_distance_pct=displacement[i,m].mean(),
                               rv_increment_1_pp=change[i,m,0,0].mean(),
                               rv_increment_5_pp=change[i,m,2,0].mean()))
        contrasts=change[i,0]-change[i,1]
        rows=[]
        for h,values in (("H1",contrasts[:,0]),("H2",contrasts[:,2]-contrasts[:,1]),("H3",change[i,2,:,0])):
            for k,x in zip(STEPS,values,strict=True):
                test=sign_test(x) if h=="H3" else paired_mean_test(x)
                rows.append(dict(mode=mode,h=h,step=k,n=len(x),estimate=test["effect"],
                                 ci_low=test["ci95"][0],ci_high=test["ci95"][1],mean_pp=x.mean(),
                                 lower=int((x<0).sum()),higher=int((x>0).sum()),p=test["p"]))
        for r,adj in zip(rows,holm([r["p"] for r in rows]),strict=True): r["p_holm12"]=adj
        secondary.extend(rows)
    pd.DataFrame(secondary).to_csv(HERE/"hypotheses.csv",index=False)
    pd.DataFrame(detail).to_csv(HERE/"levels.csv",index=False)


if __name__=="__main__":
    run()
