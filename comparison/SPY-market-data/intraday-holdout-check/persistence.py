# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""A single change to the time constant, preserving shocks and all other parameters."""
import json

import numpy as np
from scipy.signal import lfilter

from clock_profile import HERE, ORIGINAL, EVAL, paths, tapes
from metrics import summarize
from spy_sessions import load_quarters
from validate_clock import save


def long_tapes(params,seeds,minutes=30):
    news,clients = tapes(dict(params,intraday_sd=0.),seeds)
    rho = np.exp(-1./minutes)
    sd = params["intraday_sd"]
    for i,seed in enumerate(seeds):
        rng = np.random.default_rng(np.random.SeedSequence(int(seed),spawn_key=(2201,)))
        e = rng.standard_normal((4,390))
        e[:,1:] *= np.sqrt(1-rho*rho)
        state = lfilter([1.],[1.,-rho],e,axis=1)
        multiplier = np.exp(sd*state-sd*sd)
        news[i] *= multiplier
        clients[i] *= multiplier
    return news,clients


def run():
    small = EVAL[:4]
    for test,ref in zip(long_tapes(ORIGINAL,small,15),tapes(ORIGINAL,small),strict=True):
        np.testing.assert_allclose(test,ref,rtol=1e-14,atol=1e-17)
    current = summarize(paths(tapes(ORIGINAL,EVAL),ORIGINAL,1,0,0),False)
    proposed = summarize(paths(long_tapes(ORIGINAL,EVAL),ORIGINAL,1,0,0),False)
    measured = {q:summarize(x,True) for q,x in load_quarters(include_2024=True).items()}
    observed = measured["2024Q1"]
    def gain(k):
        return abs(current[k][0]-observed[k][0])-abs(proposed[k][0]-observed[k][0])
    gain_limits = dict(mean_day_rv_pct=-.03,acf1=-.02,abs_acf1_daily_scaled=-.02,
                       abs_acf5_daily_scaled=-.02,abs_acf15_daily_scaled=0.,abs_acf30_daily_scaled=.01)
    accepted = all(gain(k)>=v for k,v in gain_limits.items())
    combined = {**measured,"model_15":current,"model_30":proposed}
    save("persistence_validation.csv",[dict(sample=sample,metric=k,point=v[0],lo95=v[1],hi95=v[2])
                for sample,vals in combined.items() for k,v in vals.items()])
    decision = dict(accept=accepted,decay_minutes=30 if accepted else 15,params=ORIGINAL,
                    source_quarter="2023Q2",confirming_quarter="2024Q1",gains={k:gain(k) for k in gain_limits},
                    minimum_gains=gain_limits,train_flow_multipliers=[1.,1.,1.])
    (HERE/"persistence_decision.json").write_text(json.dumps(decision,indent=2)+"\n")
    print(decision)


if __name__=="__main__":
    run()
