# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Extend the original per-agent accounts to 5- and 15-minute hedges."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parent))
from run import HERE, SEEDS, GROUPS, CONFIGS, fitted
from market_accounting import simulate_batch
from summarize import main as summarize, stats, save
sys.path.insert(0,str(HERE.parents[1]/"hedge-frequency-and-rv/h3-frequency"))
from market_frequency import simulate_batch as reference

NEW = [(d,g,k) for d in (.5,1.,2.) for g in (-1,1) for k in (5,15)]
ALL = sorted([cfg for cfg in CONFIGS if cfg[1]] + NEW)
FIELDS = ("agent_pnl","client_noise_pnl","dealer_option_pnl")


def simulate(job):
    (depth,gamma,k), start = job
    seeds = SEEDS[start:start+64]
    fit,vol,reaction = fitted()
    args = dict(depth=depth,gamma_sign=gamma,rebalance=True,minute_sigma=fit["minute_sigma"],
                seasonality=fit["seasonality"],volatility_model=vol,news_pass=reaction,hedge_every=k)
    a = simulate_batch(seeds,**args)
    if start==0:
        for name,expected in reference(seeds[:2],**args).items():
            np.testing.assert_array_equal(a[name][:2],expected)
    assert a["cash_error"].max()<1e-4 and a["shares_error"].max()<1e-6
    assert not a["hedge_flow"][:,:,np.arange(390)%k!=0].any()
    np.testing.assert_allclose(a["dealer_pnl"],a["agent_pnl"][:,:,80:].sum(axis=-1),atol=1e-7,rtol=0)
    return a["agent_pnl"],a["client_noise_pnl"],a["option_pnl"]


def main():
    original = np.load(HERE/"daily.npz")
    np.testing.assert_array_equal(original["seeds"],SEEDS)
    np.testing.assert_array_equal(original["configs"],CONFIGS)
    panels = {cfg:[] for cfg in ALL}
    for f in FIELDS:
        data = original[f]
        for i,cfg in enumerate(CONFIGS):
            if cfg in panels:
                panels[cfg].append(data[i])
    jobs = [(cfg,start) for cfg in NEW for start in range(0,len(SEEDS),64)]
    with ProcessPoolExecutor(4) as pool:
        blocks = list(pool.map(simulate,jobs))
    for i,cfg in enumerate(NEW):
        panels[cfg]=[np.concatenate([b[j] for b in blocks[4*i:4*i+4]]) for j in range(3)]
    np.savez_compressed(OUT/"daily.npz",configs=ALL,seeds=SEEDS,
                        **{f:np.stack([panels[cfg][j] for cfg in ALL]) for j,f in enumerate(FIELDS)})
    summarize(OUT,ALL,schedules=True)
    rows=[]
    for depth in (.5,1.,2.):
        for gamma in (-1,1):
            for faster,slower in combinations((1,5,15,0),2):
                for group,sl in GROUPS.items():
                    a,b=(panels[depth,gamma,h][0][:,:,sl].sum(axis=2) for h in (faster,slower))
                    rows.append(dict(depth=depth,gamma=gamma,group=group,first=faster,
                                     second=slower,**stats(a-b)))
    save(rows,"direct.csv",OUT)


if __name__=="__main__":
    main()
