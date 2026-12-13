# OpenAI Codex (https://openai.com/codex/).
"""ACF mechanism attribution, option-free training and external audit. Original: OpenAI Codex."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import kurtosis
from market import simulate_batch

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
FIT=json.loads((ROOT/'v4_fit.json').read_text())
CAL_SEEDS=range(9170000,9170048)
TEST_SEEDS=range(20261122,20261186)

def simulate(seeds,amplitude=None,**knobs):
    spec=FIT['volatility_model'].copy()
    if amplitude is not None:
        spec['news_scale']=amplitude
    return simulate_batch(seeds,1,0,False,FIT['minute_sigma'],version=1,seasonality=FIT['seasonality'],
                          volatility_model=spec,**knobs)

def moments(x):
    left,right=x[...,:-1],x[...,1:]
    return np.stack([np.ones_like(left).sum(axis=-1),left.sum(axis=-1),right.sum(axis=-1),
                     (left*left).sum(axis=-1),(right*right).sum(axis=-1),(right*left).sum(axis=-1)],axis=-1)

def corr(m):
    n,x,y,xx,yy,xy=np.moveaxis(m,-1,0)
    return (xy-x*y/n)/np.sqrt((xx-x*x/n)*(yy-y*y/n))

def acf(x):
    return float(corr(moments(x).reshape(-1,6).sum(axis=0)))

def bootstrap(x, empirical):
    m=moments(x)
    rng=np.random.default_rng(202611)
    if empirical:
        n=len(m)
        starts=rng.integers(n,size=(5000,(n+4)//5))
        idx=((starts[...,None]+np.arange(5))%n).reshape(5000,-1)[:,:n]
    else:
        m=m.sum(axis=1)
        idx=rng.integers(len(m),size=(5000,len(m)))
    return np.quantile(corr(m[idx].sum(axis=1)),[.025,.975]).tolist()

def dump(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')

def csv_out(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def train():
    target=json.loads((ROOT/'training_targets.json').read_text())
    def residual(par):
        w,amplitude=par
        x=simulate(CAL_SEEDS,amplitude,news_pass=w)['returns']
        return [acf(x)-target['acf1'],np.log(np.sqrt(np.mean(x*x))/target['rms'])]
    opt=least_squares(residual,[.5,1.],bounds=([0,.5],[1,1.6]),xtol=1e-8,ftol=1e-8,gtol=1e-8)
    if not opt.success:
        raise RuntimeError(opt.message)
    w,amp=opt.x
    dump(OUT/'frozen.json',dict(news_pass=w,amplitude=amp,training_errors=opt.fun.tolist(),
         training_target=target,calibration_seed_count=len(CAL_SEEDS),volatility_params_hash=hashlib.sha256((ROOT/'v4_fit.json').read_bytes()).hexdigest()))

def audit():
    variants=[('v4',{}),('no_trend',dict(trend_factor=0)),('no_client_noise',dict(client_factor=0)),
              ('public_news_immediate',dict(news_pass=1)),
              ('immediate_and_no_trend',dict(news_pass=1,trend_factor=0)),
              ('news_only_original',dict(trend_factor=0,client_factor=0)),
              ('immediate_news_only',dict(news_pass=1,trend_factor=0,client_factor=0))]
    rows=[]
    for name,knobs in variants:
        sim=simulate(TEST_SEEDS,audit=True,**knobs)
        x=sim['returns']; prev=x[...,:-1].ravel()
        den=prev.std()*x[...,1:].std()
        parts={k:np.mean((prev-prev.mean())*sim[k][...,1:].ravel())/den for k in
               ['new_info','old_gap','trend','client','hedge']}
        obs=acf(x)
        np.testing.assert_allclose(sum(parts.values()),obs,atol=1e-12)
        ci=bootstrap(x,False)
        rows.append(dict(case=name,acf1=obs,ci_low=ci[0],ci_high=ci[1],**parts))
    csv_out(OUT/'ablation.csv',rows)

def validate():
    from data_audit import load_fresh_holdout
    par=json.loads((OUT/'frozen.json').read_text())
    panels=[('SPY_Q2_2023',load_fresh_holdout(),True),('v4',simulate(TEST_SEEDS)['returns'],False),
            ('candidate',simulate(TEST_SEEDS,par['amplitude'],news_pass=par['news_pass'])['returns'],False)]
    rows=[]
    for label,x,empirical in panels:
        ci=bootstrap(x,empirical)
        s=x.reshape(-1,390)
        rows.append(dict(market=label,days=len(s),acf1=acf(x),ci_low=ci[0],ci_high=ci[1],
                    abs_acf1=acf(abs(x)),day_RV_pct=100*np.sqrt((s*s).sum(axis=1)).mean(),
                    excess_kurtosis=float(kurtosis(s.ravel(),bias=False)),frac_over_3_day_sd=np.mean(abs(s)>3*s.std(axis=1,keepdims=True))))
    csv_out(OUT/'validation.csv',rows)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step',choices=['audit','train','validate'])
    step=parser.parse_args().step
    OUT.mkdir(exist_ok=True)
    {'train':train,'validate':validate,'audit':audit}[step]()
