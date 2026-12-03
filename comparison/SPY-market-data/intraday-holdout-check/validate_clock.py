# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Validate the frozen Q2 background against complete sessions in the next two quarters."""
import csv
import json

import numpy as np

from clock_profile import (EVAL, HERE, ORIGINAL, TRAIN, UNIT, sim, train, variance_shares)
from spy_sessions import load_quarters
from metrics import summarize


def save(name,rows):
    with (HERE/name).open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def clock_adjusted(grid,profile):
    """Remove training half-hour seasonality, then scale each day by its RMS."""
    x = np.abs(grid.reshape(-1,390))/np.sqrt(np.repeat(13*profile,30))
    x /= np.sqrt(np.mean(x*x,axis=1,keepdims=True))
    return {f"lag{k}":float(np.corrcoef(x[:,:-k].ravel(),x[:,k:].ravel())[0,1])
            for k in (1,5,15,30)}


def run():
    trained = train()
    panels = load_quarters()
    panels["model"] = sim(ORIGINAL,EVAL)
    profiles = {"SPY":variance_shares(panels["2023Q2"]),
                "model":variance_shares(sim(ORIGINAL,TRAIN))}
    if trained["adjustment_triggered"]:
        params,clock = trained["params"],trained["multipliers"]
        panels["trial"] = sim(params,EVAL,clock)
        profiles["trial"] = variance_shares(sim(params,TRAIN,clock))
    stats, rows, bins, normalized = {}, [], [], []
    for name,x in panels.items():
        empirical = name.startswith("20")
        stats[name] = summarize(x,empirical)
        rows.extend(dict(sample=name,metric=k,point=v[0],lo95=v[1],hi95=v[2])
                    for k,v in stats[name].items())
        bins.extend(dict(sample=name,half_hour=i+1,variance_share_pct=v*100)
                    for i,v in enumerate(variance_shares(x)))
        normalized.append(dict(sample=name,**clock_adjusted(x,profiles["SPY" if empirical else name])))
    save("validation.csv",rows)
    save("half_hours.csv",bins)
    save("adjusted_persistence.csv",normalized)

    accept = trained["adjustment_triggered"]
    checks = {}
    if accept:
        for q in ("2023Q3","2023Q4"):
            def error(m,k):
                return abs(stats[q][k][0]-stats[m][k][0])
            edges = ("first30_var_pct","last30_var_pct")
            improvement = max(error("model",k) for k in edges)-max(error("trial",k) for k in edges)
            ok = improvement>=1. and all(error("trial",k)-error("model",k)<=limit
                     for k,limit in [("mean_day_rv_pct",.03),("acf1",.02),("abs_acf1_daily_scaled",.02)])
            accept &= ok
            checks[q] = dict(peak_error_reduction_pp=improvement,pass_rule=bool(ok))
    decision=dict(adjustment_triggered=trained["adjustment_triggered"],apply_adjustment=bool(accept),
                  checks=checks,used_params=trained["params"] if accept else ORIGINAL,
                  used_flow_multipliers=trained["multipliers"] if accept else list(UNIT),
                  evaluation_seeds=[EVAL[0],EVAL[-1]])
    (HERE/"decision.json").write_text(json.dumps(decision,indent=2)+"\n")


if __name__=="__main__":
    run()
