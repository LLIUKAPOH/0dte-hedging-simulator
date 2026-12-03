# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Independent reconstruction of ambiguous auctions and seed-level summaries."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import ndtr

HERE=Path(__file__).resolve().parent
events=pd.read_csv(HERE/"ambiguous.csv.gz")
pairs=pd.read_csv(HERE/"root_pairs.csv.gz")
freq=pd.read_csv(HERE/"frequency.csv")
rv=pd.read_csv(HERE/"rv_pairs.csv.gz")
contrasts=pd.read_csv(HERE/"rv_contrasts.csv")
max_error=0.
for row in events.itertuples():
    a,b,w,m=row.a,row.b,row.w,row.log_moneyness_before
    # Restrict to actual three-root observations; synthetic tangencies have their own tests.
    assert row.count==3
    z=np.sqrt(-2*np.log(w*np.sqrt(2*np.pi)/a))
    turns=(-m-.5*w*w-w*z,-m-.5*w*w+w*z)
    def residual(x):
        return (x-b)-a*ndtr((m+x)/w+.5*w)
    bracket=[b-1e-15,*turns,b+a+1e-15]
    checked=np.array([brentq(residual,l,r,xtol=1e-18) for l,r in zip(bracket[:-1],bracket[1:],strict=True)])
    archive=[row.low,row.mid_or_high,row.high_if_three]
    max_error=max(max_error,float(np.max(np.abs(checked-archive))))
    assert checked[0]<checked[1]<checked[2]
    assert np.argmin(np.abs(checked))==row.previous_index
    assert np.array([0,2])[np.argmin(np.abs(checked[[0,2]]-row.no_dealer_move))]==row.anchor_index
assert max_error<1e-13
for f in freq.itertuples():
    sub=events.query("path==@f.path and depth==@f.depth")
    assert (len(sub),sub.seed.nunique(),(sub.remaining<=60).sum())==(
        f.multiple,f.paths_with_events,f.last60_multiple)
    path=pairs.query("depth==@f.depth and window=='all' and path==@f.path")
    assert len(path)==256 and path.auctions.eq(1170).all()
    assert abs((path.multiple/path.auctions).mean()*100-f.minute_rate_pct)<1e-12
daily=rv.query("window=='day'").pivot(index=["depth","step","seed"],columns="path",values="rv")
for r in contrasts.itertuples():
    x=daily.loc[(r.depth,r.step)]
    diff=x[r.first]-x[r.second]
    np.testing.assert_allclose(diff.mean(),r.mean,atol=1e-14)
    assert r.lower+r.equal+r.higher==256
print(json.dumps(dict(reconstructed_ambiguities=len(events),max_scalar_error=max_error,
                      checked_frequency_rows=len(freq),checked_rv_contrasts=len(contrasts))))
