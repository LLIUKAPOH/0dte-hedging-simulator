# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Record all 100 balance sheets on the same tapes as v5."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"v5"))
from settings import fitted
from market import simulate_batch as frozen_engine
from market_accounting import simulate_batch

GROUPS = {"fundamentalists":slice(0,40),"chartists":slice(40,60),
          "clients":slice(60,80),"dealers":slice(80,100)}
SEEDS = np.arange(48000000,48000256)
CONFIGS = [(d,g,h) for d in (.5,1.,2.) for g in (-1,1) for h in (0,1)]+[(1.,0,0)]


def block(job):
    (depth,gamma,active), i = job
    fit,model,reaction=fitted()
    seeds=SEEDS[i:i+64]
    params=dict(depth=depth,gamma_sign=gamma,rebalance=bool(active),minute_sigma=fit["minute_sigma"],
                version=3 if gamma else 1,seasonality=fit["seasonality"],volatility_model=model,news_pass=reaction)
    a=simulate_batch(seeds,**params)
    if i==0:
        ref=frozen_engine(seeds[:2],**params)
        for key,value in ref.items():
            np.testing.assert_array_equal(a[key][:2],value)
    assert a["cash_error"].max()<1e-4 and a["shares_error"].max()<1e-6
    np.testing.assert_allclose(a["dealer_pnl"],a["agent_pnl"][:,:,80:].sum(axis=-1),atol=1e-7,rtol=0)
    return a["agent_pnl"],a["client_noise_pnl"],a["option_pnl"]


if __name__=="__main__":
    jobs=[(cfg,i) for cfg in CONFIGS for i in range(0,len(SEEDS),64)]
    with ProcessPoolExecutor(4) as pool:
        blocks=list(pool.map(block,jobs))
    def panel(k):
        return np.stack([np.concatenate([row[k] for row in blocks[i:i+4]]) for i in range(0,len(blocks),4)])
    np.savez_compressed(HERE/"daily.npz",configs=CONFIGS,seeds=SEEDS,agent_pnl=panel(0),
                        client_noise_pnl=panel(1),dealer_option_pnl=panel(2))
