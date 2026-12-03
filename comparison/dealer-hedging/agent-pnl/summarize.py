# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Cluster daily observations by seed; report group totals and per-agent outcomes."""
import numpy as np
import pandas as pd
from scipy.stats import t

from run import CONFIGS, GROUPS, HERE, SEEDS


def stats(daily):
    x = daily.mean(axis=1)
    sd = x.std(ddof=1)
    half = t.ppf(.975,len(x)-1)*sd/np.sqrt(len(x))
    return dict(mean=x.mean(),low=x.mean()-half,high=x.mean()+half,median=np.median(x),
                seed_sd=sd,positive_seeds=int((x>0).sum()),daily_rms=np.sqrt(np.mean(daily**2)))


def save(rows,name, folder):
    pd.DataFrame(rows).to_csv(folder/name,index=False,float_format="%.12g")


def main(folder=HERE, configs=CONFIGS, schedules=False):
    groups,individual,comparisons,parts=[],[],[],[]
    slopes=np.linspace(.7,1.3,40)
    bias=np.linspace(-.35,.35,40)
    bias-=np.average(bias,weights=slopes)
    weighted_reactions=np.linspace(.55,.95,40)
    memory=np.linspace(3,30,20)
    weights=np.linspace(.5,1.5,20)/20
    data=np.load(folder/"daily.npz")
    np.testing.assert_array_equal(data["configs"],configs)
    np.testing.assert_array_equal(data["seeds"],SEEDS)
    panel=data["agent_pnl"]
    assert panel.shape==(len(configs),len(SEEDS),3,100) and np.isfinite(panel).all()
    for i,(depth,gamma,active) in enumerate(configs):
        key=dict(depth=depth,gamma=gamma,active=int(bool(active)))
        if schedules:
            key["hedge_minutes"] = active
        a=panel[i]
        for group,sl in GROUPS.items():
            g=a[:,:,sl]
            agg=stats(g.sum(axis=2))
            if schedules:
                agg["daily_sd"] = g.sum(axis=2).std(ddof=1)
            groups.append(dict(**key,group=group,agents=g.shape[-1],**agg,per_agent=agg["mean"]/g.shape[-1]))
            for j in range(g.shape[-1]):
                meta={}
                if group=="fundamentalists":
                    meta=dict(reaction=weighted_reactions[j],slope_weight=slopes[j],bias_in_sigma=bias[j])
                elif group=="chartists":
                    meta=dict(ema_period=memory[j])
                else:
                    meta=dict(paired_option_units=(1 if group=="dealers" else -1)*gamma*650*weights[j])
                individual.append(dict(**key,group=group,id=j+1,**meta,**stats(g[:,:,j])))
        for label,sl1,sl2 in [("fund_fast_minus_slow",slice(20,40),slice(0,20)),
                              ("chart_short_minus_long",slice(40,50),slice(50,60))]:
            x=a[:,:,sl1].mean(axis=2); y=a[:,:,sl2].mean(axis=2)
            comparisons.append(dict(**key,contrast=label,first=x.mean(),second=y.mean(),**stats(x-y)))
        dealer=a[:,:,80:].sum(axis=2)
        opt=data["dealer_option_pnl"][i]
        noise=data["client_noise_pnl"][i].sum(axis=2)
        for label,x in [("client_random_stock",noise),("client_boundary_stock_and_option",a[:,:,60:80].sum(axis=2)-noise),
                        ("dealer_option",opt),("dealer_stock",dealer-opt)]:
            parts.append(dict(**key,component=label,**stats(x)))
        if active:
            fixed=panel[configs.index((depth,gamma,0))]
            for group,sl in GROUPS.items():
                x=a[:,:,sl].sum(axis=2);y=fixed[:,:,sl].sum(axis=2)
                comparisons.append(dict(**key,contrast=group+"_total_active_minus_fixed",
                                        first=x.mean(),second=y.mean(),**stats(x-y)))
    save(groups,"groups.csv",folder);save(individual,"individual.csv",folder)
    save(comparisons,"paired.csv",folder);save(parts,"components.csv",folder)
    print("Max absolute daily net P&L",abs(panel.sum(axis=3)).max())


if __name__=="__main__":
    main()
