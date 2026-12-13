# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Tests specified in PROTOCOL.md. Code: OpenAI Codex, 2026-11-22. Tests use scipy.stats."""
import numpy as np
from scipy import stats

def mean_interval(x):
    x = np.asarray(x, dtype=float)
    center = float(x.mean())
    radius = stats.t.ppf(.975, len(x)-1)*stats.sem(x)
    return center, float(center-radius), float(center+radius)

def paired_mean_test(x):
    x = np.asarray(x)
    center, lo, hi = mean_interval(x)
    test = stats.ttest_1samp(x, popmean=0., alternative="greater")
    gen = np.random.default_rng(107)
    boot = gen.choice(x, size=(10000,len(x)), replace=True).mean(axis=1)
    q25,q75 = np.quantile(x,[.25,.75])
    fence = 1.5*(q75-q25)
    return dict(method="one-sided one-sample t on paired seed contrasts", n=len(x),
                effect=center, unit="volatility percentage points", se=float(stats.sem(x)),
                ci95=[lo,hi], statistic=float(test.statistic), p=float(test.pvalue),
                skewness=float(stats.skew(x)), outside_tukey_fences=int(((x<q25-fence)|(x>q75+fence)).sum()),
                bootstrap_ci95=np.quantile(boot,[.025,.975]).tolist())

def sign_test(x):
    x=np.asarray(x)
    nonzero=x[x!=0]
    if not len(nonzero):
        return dict(method="exact sign test",n=0,ties=len(x),effect=None,unit="fraction negative",
                    ci95=[0.,1.],statistic=0,p=1.,median_delta_pp=0.)
    k=int((nonzero<0).sum())
    two_sided=stats.binomtest(k,len(nonzero))
    interval=two_sided.proportion_ci(confidence_level=.95)
    return dict(method="exact one-sided sign test",n=len(nonzero),ties=len(x)-len(nonzero),
                effect=k/len(nonzero),unit="fraction negative",ci95=list(interval),statistic=k,
                p=float(stats.binomtest(k,len(nonzero),alternative="greater").pvalue),
                median_delta_pp=float(np.median(x)))

def holm(pvalues):
    p=np.asarray(pvalues)
    order=np.argsort(p)
    adj=np.empty(len(p))
    adj[order]=np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))
    return adj.tolist()

def realized_vols(returns):
    r=np.asarray(returns)
    if r.ndim!=3 or r.shape[-1]!=390:
        raise ValueError("expected batch of complete 390-minute sessions")
    def rv(start,end):
        return (100*np.sqrt(np.square(r[:,:,start:end]).sum(axis=2))).mean(axis=1)
    return dict(day=rv(0,390),previous=rv(270,330),last=rv(330,390))
