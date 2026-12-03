# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Paired same-expiry call baskets around the opening spot on frozen v5."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.stats import binomtest, ttest_1samp

HERE = Path(__file__).resolve().parent
COMP = HERE.parents[2]
ROOT = COMP.parent
sys.path[:0] = [str(COMP/"hedge-frequency-and-rv/h3-current-auction-stress"),
                str(COMP/"hedge-frequency-and-rv/h3-clock-checks"), str(ROOT/"v5")]
from engine import _tapes
from phase_replication import mean_session_rv
from settings import fitted
from inference import mean_interval, holm
import market

SEEDS = tuple(range(96310000, 96310256))
PORTFOLIOS = {"atm": [0.], "narrow": [-.5, 0., .5], "wide": [-1., -.5, 0., .5, 1.],
              "wide_gamma": [-1., -.5, 0., .5, 1.]}
MARKETS = ((-1,.5),(-1,2.),(1,1.))
STEPS = (1,3,5,15)
WINDOWS = {"day": slice(None), "previous": slice(270,330), "last": slice(330,390)}
FIT,VOL,RESPONSE = fitted()


def path(tape,depth,sign,portfolio,active):
    news,clients = tape
    n = len(news)
    sigma = FIT["minute_sigma"]
    weights = np.linspace(.7,1.3,40)
    reaction = np.average(np.linspace(.55,.95,40), weights=weights)
    news_response = reaction+(1-reaction)*RESPONSE
    inv_slope = sigma/(market.BASE_FLOW*depth)
    alpha = 2/(1+np.linspace(3,30,20))
    trends = np.zeros((n,20))
    gap = np.zeros(n)
    var = np.full(n,sigma**2)
    z = np.array(PORTFOLIOS[portfolio])
    out = np.empty((n,3,390))
    gamma_ratio,abs_units = [],[]
    for day in range(4):
        open_w = np.sqrt(390*var)
        log_strikes = open_w[:,None]*z
        log_spot_from_open = np.zeros(n)
        open_d1 = .5*open_w[:,None] - z
        # Both gamma expressions share 1/(S_open * w_open * sqrt(2*pi)).
        ratio = np.mean(np.exp(-.5*open_d1**2),axis=1)/np.exp(-.5*(.5*open_w)**2)
        units = sign*market.OPTION_UNITS*np.ones(n)
        if portfolio == "wide_gamma":
            units /= ratio
            np.testing.assert_allclose(abs(units)*ratio,market.OPTION_UNITS,rtol=1e-13)
        last_delta = ndtr(open_d1).mean(axis=1)
        if day:
            gamma_ratio.append(abs(units)*ratio/market.OPTION_UNITS)
            abs_units.append(abs(units))
        for m in range(390):
            shock = news[:,day,m]
            move = reaction*gap + news_response*shock + inv_slope*(
                np.tanh(trends).sum(axis=1)*market.BASE_FLOW*.20/20 + clients[:,day,m])
            if active:
                w = np.sqrt(var*(390-m))[:,None]
                d1 = (log_spot_from_open[:,None]-log_strikes)/w + .5*w
                delta = ndtr(d1).mean(axis=1)
                move += inv_slope*units*(last_delta-delta)
                last_delta = delta
            gap += shock-move
            log_spot_from_open += move
            trends += alpha*(move[:,None]/sigma-trends)
            var = np.maximum(.97*var+.03*move**2,(.05*sigma)**2)
            if day:
                out[:,day-1,m] = move
    return out,np.mean(gamma_ratio,axis=0),np.mean(abs_units,axis=0)


def validate():
    seeds = SEEDS[:4]
    tape = _tapes(seeds)
    errors = {}
    for sign,depth in MARKETS:
        for active in (False, True):
            actual,_,_ = path(tape,depth,sign,"atm",active)
            ref = market.simulate_batch(seeds,depth,sign,active,FIT["minute_sigma"],
                                        seasonality=FIT["seasonality"],volatility_model=VOL,
                                        news_pass=RESPONSE)["returns"]
            errors[f"{sign}/{depth}/{active}"] = float(np.abs(actual-ref).max())
            np.testing.assert_allclose(actual,ref,atol=5e-12,rtol=0)
    (HERE/"audit.json").write_text(json.dumps(errors,indent=2)+"\n")


def generate():
    panels, book = [], []
    tape = _tapes(SEEDS)
    for sign,depth in MARKETS:
        control,_,_ = path(tape,depth,sign,"atm",False)
        for portfolio in PORTFOLIOS:
            active,ratios,sizes = path(tape,depth,sign,portfolio,True)
            book.extend(dict(seed=s,portfolio=portfolio,depth=depth,sign=sign,
                             mean_opening_abs_units=u,mean_opening_gamma_ratio=g)
                        for s,u,g in zip(SEEDS,sizes,ratios,strict=True))
            for win,sel in WINDOWS.items():
                for k in STEPS:
                    fixed,dyn = [np.mean([mean_session_rv(x[...,sel],k,phase,"full") for phase in range(k)],axis=0)
                                 for x in (control,active)]
                    panels.extend(dict(seed=s,portfolio=portfolio,sign=sign,depth=depth,window=win,
                                       rv_step=k,fixed_rv=a,active_rv=b)
                                  for s,a,b in zip(SEEDS,fixed,dyn,strict=True))
    p=pd.DataFrame(panels)
    p.to_csv(HERE/"pairs.csv.gz",index=False,compression="gzip")
    pd.DataFrame(book).to_csv(HERE/"opening_books.csv.gz",index=False,compression="gzip")
    return p


def summarize(p):
    assert len(p)==4*3*3*4*len(SEEDS)
    idx = ["portfolio","rv_step","sign","depth","window","seed"]
    s = p.assign(delta=p.active_rv-p.fixed_rv).set_index(idx).delta.sort_index()
    assert s.index.is_unique and np.isfinite(s).all()
    summary, direct, series = [], [], {}
    for book in PORTFOLIOS:
        for k in STEPS:
            def effect(sign,depth,window):
                return s.loc[book,k,sign,depth,window].loc[list(SEEDS)].to_numpy()
            def depth_contrast(window):
                return effect(-1,.5,window)-effect(-1,2.,window)
            values = (depth_contrast("day"),depth_contrast("last")-depth_contrast("previous"),
                      effect(1,1.,"day"))
            for h,x in zip(("H1","H2","H3"),values,strict=True):
                series[book,k,h]=x
                mean,low,high = mean_interval(x)
                wins,nonzero = int(np.sum(x<0)),int(np.count_nonzero(x))
                if h=="H3":
                    prob = binomtest(wins,nonzero)
                    ci=prob.proportion_ci()
                    est,lo,hi,pv = wins/nonzero,ci.low,ci.high,binomtest(wins,nonzero,alternative="greater").pvalue
                else:
                    est,lo,hi,pv = mean,low,high,ttest_1samp(x,0,alternative="greater").pvalue
                summary.append(dict(portfolio=book,step=k,hypothesis=h,estimate=est,lo=lo,hi=hi,p=pv,
                                    mean_pp=mean,mean_lo=low,mean_hi=high,lower=wins,higher=int(sum(x>0)),
                                    lower_001=int(sum(x<-.01)),higher_001=int(sum(x>.01))))
                if book=="atm":
                    continue
                original=series["atm",k,h]
                delta=x-original
                mean_pp,delta_lo,delta_hi = mean_interval(delta)
                gained=lost=None
                if h=="H3":
                    b = (x<0).astype(float)-(original<0)
                    gained,lost=int(np.sum(b>0)),int(np.sum(b<0))
                    estimate=float(b.mean())
                    rng=np.random.default_rng(601)
                    lo,hi=np.quantile(rng.choice(b,(10000,len(b)),replace=True).mean(axis=1),(.025,.975))
                    pv=binomtest(gained,gained+lost).pvalue if gained+lost else 1.
                else:
                    estimate,lo,hi=mean_pp,delta_lo,delta_hi
                    pv=ttest_1samp(delta,0).pvalue
                primary=(book=="wide" and k==1 and h=="H2")
                direct.append(dict(portfolio=book,step=k,hypothesis=h,primary=primary,change=estimate,lo=lo,hi=hi,
                                   gained=gained,lost=lost,p=pv,mean_pp=mean_pp,mean_lo=delta_lo,mean_hi=delta_hi))
    a,b=pd.DataFrame(summary),pd.DataFrame(direct)
    a["p_holm_12"]=a.groupby("portfolio").p.transform(lambda x:holm(x.to_numpy()))
    b.loc[~b.primary,"p_holm_35"]=holm(b.loc[~b.primary,"p"])
    a.to_csv(HERE/"summary.csv",index=False)
    b.to_csv(HERE/"direct.csv",index=False)
    print(b[b.primary].to_string(index=False))


if __name__ == "__main__":
    validate()
    summarize(generate())
