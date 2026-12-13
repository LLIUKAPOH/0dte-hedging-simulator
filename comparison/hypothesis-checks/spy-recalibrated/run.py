# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Generate paired RV panels; keep seed as the last dimension of every panel."""
from concurrent.futures import ProcessPoolExecutor
import json
import sys

import numpy as np

from paths import (BASE, COMP, DEPTHS, HERE, Q2, SCENARIOS, SEEDS, STEPS,
                   background, engine, fit_intraday, mean_session_rv, paths, tapes)
import market as v5

MARKETS = ((-1,.5), (-1,2.), (1,1.))
WINDOWS = {"day":slice(None), "previous":slice(270,330), "last":slice(330,390)}
CASES = {label:dict(config=cfg) for label,cfg in SCENARIOS.items()}
CASES.update(news_half=dict(news_factor=.5), news_double=dict(news_factor=2.),
             units_325=dict(units=325), units_1300=dict(units=1300),
             flat=dict(flat=True), floor120=dict(floor=120))
RULES = ("negative_lag","positive_lag","positive_current")


def rv(path, step):
    return np.mean([mean_session_rv(path,step,off,"full") for off in range(step)],axis=0)


def primary(data, params, case, *, config=None):
    kw = CASES[case].copy() if config is None else dict(config=config)
    units = kw.pop("units",650)
    kw.pop("flat",None)
    values = np.empty((3,4,3,2,len(SEEDS)))
    for i,(sign,d) in enumerate(MARKETS):
        for h in (0,1):
            path = paths(data,params,d,sign*units,h,**kw)
            for j,k in enumerate(STEPS):
                for w,window in enumerate(WINDOWS.values()):
                    values[i,j,w,h] = rv(path[...,window], k)
    return values


def schedules(data, params, depth):
    values = np.empty((3,5,4,len(SEEDS)))
    fixed = paths(data,params,depth,0,0)
    values[:,0] = np.stack([rv(fixed,k) for k in STEPS])
    for i,rule in enumerate(RULES):
        sign = -1 if rule == "negative_lag" else 1
        for j,h in enumerate(STEPS,1):
            p = paths(data,params,depth,sign*650,h,current=rule=="positive_current")
            values[i,j] = np.stack([rv(p,k) for k in STEPS])
    return values


def job(task):
    group,label,params = task
    data = tapes(params,SEEDS,shuffle=label=="shuffled")
    if group=="grid":
        grid = np.stack([schedules(data,params,d) for d in DEPTHS])
        rare = paths(data,params,1,1300,15,current=True)
        fixed = paths(data,params,1,1300,0)
        large = np.stack([[rv(path,k) for k in STEPS] for path in (fixed,rare)])
        np.savez_compressed(HERE/f"grid_{label}.npz",rv=grid,rare_large=large,seeds=SEEDS,
                            depths=DEPTHS,rules=RULES,hedges=(0,*STEPS),rv_steps=STEPS)
    else:
        cases = list(CASES) if label in ("v5","q2") else ["base"]
        values = np.stack([primary(tapes(params,SEEDS,flat=True) if case=="flat" else data,params,case)
                           for case in cases])
        np.savez_compressed(HERE/f"primary_{label}.npz",rv=values,seeds=SEEDS,cases=cases,
                            markets=MARKETS,rv_steps=STEPS,windows=list(WINDOWS),hedges=(0,1))
    return group,label


def check_paths():
    seeds = SEEDS[:4]
    errors = {}
    for name,params in [("v5",BASE),("q2",Q2)]:
        data = tapes(params,seeds)
        for sign,d in MARKETS:
            for h in (0,1):
                fit,model,response = engine.fitted()
                ref = v5.simulate_batch(seeds,d,sign,bool(h),params["minute_sigma"],seasonality=fit["seasonality"],
                        news_pass=response,volatility_model=dict(model,daily_log_sd=params["daily_log_sd"]),
                        client_factor=params["client_factor"])["returns"]
                actual = paths(data,params,d,sign*650,h)
                err = float(np.abs(ref-actual).max())
                np.testing.assert_allclose(actual,ref,atol=3e-12,rtol=0)
                errors[f"{name}/{sign}/{d}/{h}"] = err
    # Current-price kernel already has independent per-agent/Brent validation.
    ref = engine.batch(seeds,{},1.,3,650,"current")
    np.testing.assert_allclose(paths(tapes(BASE,seeds),BASE,1.,650,3,current=True),ref,atol=3e-12,rtol=0)
    return errors


def main():
    check = check_paths()
    spec = fit_intraday()
    models = dict(v5=BASE,q2=Q2,intraday=spec,shuffled=spec)
    bg = {label:background(params,SEEDS,shuffle=label=="shuffled") for label,params in models.items()}
    (HERE/"audit.json").write_text(json.dumps(dict(path_max_errors=check,background=bg),indent=2)+"\n")
    tasks = [(group,label,params) for label,params in models.items()
             for group in (("primary","grid") if label in ("v5","q2") else ("primary",))]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for done in pool.map(job,tasks):
            print(*done,flush=True)
    from calibrated_results import summarize
    summarize()


if __name__ == "__main__":
    main()
