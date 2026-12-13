# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Simulate paired windows for the population and behaviour stress tests."""
import csv
import gzip
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/"v5"))
sys.path.insert(0, str(HERE.parents[1]/"hedge-frequency-and-rv/h3-clock-checks"))
from phase_replication import mean_session_rv
from settings import fitted
from market_population import simulate_batch

SEEDS = range(48000000,48000256)
STEPS = (1,3,5,15)
SCENARIOS = {
    "base": {},
    "size200": dict(population=(80,40,40,40)),
    "mix50_10": dict(population=(50,10,20,20),per_agent=True),
    "mix20_40": dict(population=(20,40,20,20),per_agent=True),
    "mix10_50": dict(population=(10,50,20,20),per_agent=True),
    "mix10_50_normalized": dict(population=(10,50,20,20)),
}
for trend in (0,.5,2):
    SCENARIOS[f"trend{trend}"] = dict(trend_factor=trend)
for rev in (.5,1.25):
    SCENARIOS[f"rev{rev}"] = dict(reversion=rev)
    for trend in (.5,2):
        SCENARIOS[f"trend{trend}_rev{rev}"] = dict(trend_factor=trend,reversion=rev)
for low,high in [(5,10),(10,20),(20,30)]:
    SCENARIOS[f"memory{low}_{high}"] = dict(memory=(low,high))

# Section 2.2 applies to every released panel. The historical correction
# still needs the excluded design, reconstructed in memory by the summaries.
DIAGNOSTIC = "size50"
DEBUG_CONFIG = dict(population=(20,10,10,10))
assert all(sum(c.get("population", (40,20,20,20))) >= 100 for c in SCENARIOS.values())


def block(job, *, config=None, depth_scale=1.):
    scenario, first = job
    if config is None:
        config = SCENARIOS[scenario]
    seeds = SEEDS[first:first+64]
    fit, model, response = fitted()
    rows = []
    for sign,depth in [(-1,.5),(-1,2.),(1,1.)]:
        pair = []
        for active in (False,True):
            output = simulate_batch(seeds, depth*depth_scale, sign, active, fit["minute_sigma"],
                                    seasonality=fit["seasonality"],volatility_model=model,
                                    news_pass=response, **config)
            assert output["cash_error"].max()<1e-4 and output["shares_error"].max()<1e-6
            r = output["returns"]
            assert np.isfinite(r).all()
            columns = {}
            for name,hours in [("day",r),("previous",r[:,:,270:330]),("last",r[:,:,330:])]:
                for step in STEPS:
                    columns[name,step] = np.mean([mean_session_rv(hours,step,phase,"full")
                                                  for phase in range(step)],axis=0)
            pair.append(columns)
        for (name,step),fixed in pair[0].items():
            rows.extend((scenario,s,sign,depth,step,name,a,b)
                        for s,a,b in zip(seeds,fixed,pair[1][name,step],strict=True))
    return rows

if __name__=="__main__":
    tmp = HERE/"pairs.tmp.gz"
    jobs = [(label,i) for label in SCENARIOS for i in range(0,len(SEEDS),64)]
    with gzip.open(tmp,"wt",newline="") as f, ProcessPoolExecutor(4) as pool:
        w=csv.writer(f,lineterminator="\n")
        w.writerow("scenario seed gamma depth step window fixed active".split())
        for i,rows in enumerate(pool.map(block,jobs),1):
            w.writerows(rows)
            if i%4==0:print(i,len(jobs),flush=True)
    tmp.replace(HERE/"pairs.csv.gz")
