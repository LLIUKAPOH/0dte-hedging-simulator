# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Run the unmodified v5 loop with an instrumented short-call clearing step."""
import csv
import gzip
import hashlib
import inspect
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import ndtr

from equilibrium import enumerate_roots, choose

HERE = Path(__file__).resolve().parent
COMP = HERE.parents[2]
sys.path[:0] = [str(COMP.parent/"v5"), str(COMP/"hedge-frequency-and-rv/h3-clock-checks")]
import market
from settings import fitted
from phase_replication import mean_session_rv

SEEDS = tuple(range(97361000,97361256))
DEPTHS = (.5,1.,2.)
RULES = ("fixed","lag","previous","anchor")
EVENT_HEADER = ("seed","depth","path","day","minute","remaining","log_moneyness_before",
                "w","b","a","no_dealer_move","slope_ratio","count","low","mid_or_high",
                "high_if_three","log_span_bp","previous_index","anchor_index")
BINS = ("all","last60","burnin")


def independent_roots(a,b,m,w):
    """Cross-check using SciPy and an independent dense mesh on the *known bracket*."""
    grid = np.linspace(b, b+a, 4097)
    def f(x):
        return x - b - a*ndtr((m+x)/w+.5*w)
    values = f(grid)
    roots = list(grid[values==0])
    for j in np.flatnonzero(values[:-1]*values[1:] < 0):
        roots.append(brentq(f,grid[j],grid[j+1],xtol=5e-17))
    # Roundoff can put a unique root numerically just outside the sampled upper end.
    if abs(values[-1]) < 2e-17 and not any(abs(x-grid[-1]) < 1e-14 for x in roots):
        roots.append(grid[-1])
    return np.array(sorted(roots))


class Recorder:
    def __init__(self, seeds, depth, rule, writer, audit):
        self.seeds = np.asarray(seeds)
        self.depth, self.rule, self.writer, self.audit = depth, rule, writer, audit
        self.counts = np.zeros((len(seeds),len(BINS),5), dtype=np.int32)
        self.maxspan = np.zeros(len(seeds))
        self.sumspan = np.zeros(len(seeds))
        self.checked_multi = 0

    def intervene(self, intercept, slopes, trend, client, units, inventory, log_s, log_k,
                  w, day, minute, lag_order):
        other = intercept.sum(axis=1)+trend.sum(axis=1)+client.sum(axis=1)
        capacity = slopes.sum()
        without = other / capacity
        m = log_s-log_k
        b = (other-inventory.sum(axis=1))/capacity
        a = -units.sum()/capacity
        roots, count, stable, ratio = enumerate_roots(a,b,m,w)
        previous,anchor = choose(roots,stable,without)
        multi = count>1
        mask = np.column_stack([np.ones(len(b),dtype=int),ratio>1,multi,
                                previous!=anchor,count==2])
        if not day:
            self.counts[:,2,:] += mask
        if day:
            self.counts[:,0,:] += mask
            if minute>=330:
                self.counts[:,1,:] += mask
            events = np.flatnonzero(multi)
            self.audit["measured_cells"] += len(b)
            if len(events):
                spans = (np.nanmax(roots[events],axis=1)-roots[events,0])*1e4
                self.maxspan[events] = np.maximum(self.maxspan[events],spans)
                self.sumspan[events] += spans
                for k,span in zip(events,spans,strict=True):
                    self.writer.writerow((self.seeds[k],self.depth,self.rule,day,minute+1,
                        390-minute,m[k],w[k],b[k],a,without[k],ratio[k],count[k],
                        roots[k,0],roots[k,1],roots[k,2] if count[k]==3 else "",
                        span,previous[k],anchor[k]))
            # Verify regular states and the first independent ambiguous state in each batch.
            checks = []
            if day==1 and minute in (0,195,389):
                checks.append(0)
            if len(events) and self.checked_multi<3:
                checks.append(events[0])
                self.checked_multi += 1
            for k in checks:
                checked = independent_roots(a,b[k],m[k],w[k])
                np.testing.assert_allclose(checked,roots[k,:count[k]],atol=5e-13,rtol=0)
                self.audit["independent_scalar_checks"] += 1
        if self.rule=="lag":
            return lag_order
        indices = previous if self.rule=="previous" else anchor
        move = roots[np.arange(len(b)),indices]
        delta = ndtr((m+move)/w+.5*w)
        chosen = -units[None,:]*delta[:,None]-inventory
        actual = (other+chosen.sum(axis=1))/capacity
        self.audit["max_selected_residual"] = max(self.audit["max_selected_residual"],
                                                  float(np.max(np.abs(move-actual))))
        return chosen

    def rows(self):
        for j,seed in enumerate(self.seeds):
            for i,window in enumerate(BINS):
                n,can,multi,different,tangent = self.counts[j,i]
                assert n == (1170,180,390)[i]
                yield dict(seed=seed,depth=self.depth,path=self.rule,window=window,
                           auctions=n,nonmonotone=can,multiple=multi,
                           selectors_differ=different,tangencies=tangent,
                           max_log_span_bp=self.maxspan[j] if i==0 else np.nan,
                           sum_log_span_bp=self.sumspan[j] if i==0 else np.nan)


def adapter(recorder):
    original = inspect.getsource(market.simulate_batch)
    line = "            move, orders = _clearing_orders(intercept,slopes,"
    if original.count(line)!=1:
        raise RuntimeError("Frozen v5 clearing step changed")
    instrumentation = """            hedges = recorder.intervene(intercept,slopes,trend_orders,
                client_orders,units,holdings[:,dealers],log_s,log_k,w,day,m,hedges)
"""
    namespace = dict(vars(market), recorder=recorder)
    exec(compile(original.replace(line,instrumentation+line),"<short-call-check>","exec"),
         namespace)
    return namespace["simulate_batch"]


def run():
    fit, model, news = fitted()
    common = dict(minute_sigma=fit["minute_sigma"],seasonality=fit["seasonality"],
                  volatility_model=model,news_pass=news,gamma_sign=-1,audit=True)
    audit = dict(measured_cells=0,independent_scalar_checks=0,max_selected_residual=0.,
                 max_cash_error=0.,max_shares_error=0.,reference_matches=0,
                 market_hash=hashlib.sha256(Path(market.__file__).read_bytes()).hexdigest())
    metrics,frequencies = [],[]
    with gzip.open(HERE/"ambiguous.csv.gz","wt",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(EVENT_HEADER)
        for depth in DEPTHS:
            for lo in range(0,len(SEEDS),64):
                seeds=SEEDS[lo:lo+64]
                fixed_news=fixed_client=None
                for rule in RULES:
                    if rule=="fixed":
                        path=market.simulate_batch(seeds,depth=depth,rebalance=False,**common)
                        fixed_news, fixed_client = path["new_info"],path["client"]
                    else:
                        recorder=Recorder(seeds,depth,rule,writer,audit)
                        path=adapter(recorder)(seeds,depth=depth,rebalance=True,**common)
                        frequencies.extend(recorder.rows())
                        np.testing.assert_array_equal(fixed_news,path["new_info"])
                        np.testing.assert_array_equal(fixed_client,path["client"])
                        if rule=="lag" and lo==0:
                            ref = market.simulate_batch(seeds[:3],depth=depth,rebalance=True,**common)
                            for key in ("returns","hedge_flow","volume","prices"):
                                np.testing.assert_array_equal(ref[key],path[key][:3])
                            audit["reference_matches"]+=3
                    for field in ("cash_error","shares_error"):
                        audit["max_"+field]=max(audit["max_"+field],float(path[field].max()))
                    r=path["returns"]
                    for step in (1,5):
                        for window,sl in (("day",slice(None)),("prev",slice(270,330)),
                                          ("last",slice(330,390))):
                            rv=np.mean([mean_session_rv(r[:,:,sl],step,i,"full")
                                        for i in range(step)],axis=0)
                            metrics.extend(dict(seed=s,depth=depth,path=rule,step=step,
                                                window=window,rv=x) for s,x in zip(seeds,rv,strict=True))
                print("Completed depth",depth,"batch",lo,flush=True)
    assert audit["measured_cells"]==256*1170*3*3
    assert audit["max_selected_residual"]<2e-13
    assert audit["max_cash_error"]<1e-5 and audit["max_shares_error"]<1e-7
    pd.DataFrame(metrics).to_csv(HERE/"rv_pairs.csv.gz",index=False)
    pd.DataFrame(frequencies).to_csv(HERE/"root_pairs.csv.gz",index=False)
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n")


if __name__=="__main__":
    run()
