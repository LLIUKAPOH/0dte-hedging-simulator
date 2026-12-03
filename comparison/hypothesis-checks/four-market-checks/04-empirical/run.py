# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Observed SPY panels for depth, option flow and the weekly-expiry rollout."""
import hashlib
import io
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
COMP = HERE.parents[2]
PILOT = COMP / "SPY-market-data/spy-second-pilot"
sys.path[:0] = [str(PILOT), str(COMP/"SPY-market-data/news-response-calibration"), str(COMP.parent/"v5")]
from analyze import load_bars, price_path
from data_audit import _source_file, CLOCKS
from inference import holm

CBOE = "https://datashop.cboe.com/download/sample/218"
PIN = "445cd9d658dc06028c286e09d4ac4818bd5884d7da8addd7509f3a0fa4840552"


def write(name, rows):
    pd.DataFrame(rows).to_csv(HERE/(name+".csv"),index=False)


def returns(day):
    at = day.sort_index()
    if at.index.strftime("%H:%M:%S").tolist() != list(CLOCKS):
        return None
    close = at.close.to_numpy(dtype=float)
    opening = at.open.iloc[0]
    if opening <= 0 or np.any(close <= 0) or not np.isfinite(np.r_[close,opening]).all():
        raise ValueError("Invalid SPY price")
    return np.diff(np.log(np.r_[opening,close]))


def options(prices):
    base=Path(os.environ.get("XDG_CACHE_HOME",Path.home()/".cache"))/"finmath-spy"
    base.mkdir(parents=True,exist_ok=True)
    archive=base/("cboe-openclose-"+PIN+".zip")
    if not archive.exists():
        data=subprocess.check_output(["curl","--fail","--silent","--show-error","--location",CBOE])
        if hashlib.sha256(data).hexdigest()!=PIN:
            raise ValueError("Updated sample; check vintage before proceeding")
        archive.write_bytes(data)
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=PIN:
        raise ValueError("Wrong Cboe sample")
    obs=[]
    r=returns(prices.loc["2025-03-28"])
    if r is None:
        raise ValueError("Incomplete overlap date")
    with zipfile.ZipFile(archive) as bundle:
        for name in bundle.namelist():
            if not name.endswith("_1.zip"):
                continue
            with zipfile.ZipFile(io.BytesIO(bundle.read(name))) as inner:
                df=pd.read_csv(inner.open(inner.namelist()[0]))
            dt=pd.to_datetime(df.trade_datetime.unique())
            assert len(dt)==1 and dt[0].date()==pd.Timestamp("2025-03-28").date()
            opt=df[(df.underlying=="SPY") & (df.expiration_date.astype(str).str.replace("-","")=="20250328")].copy()
            assert len(opt) and (opt.days_to_expire==0).all()
            pos=(dt[0].hour*60+dt[0].minute)-(9*60+30)
            for kind,contracts in opt.groupby("call_or_put"):
                buy=int(contracts.mm_buy_vol.sum())
                sell=int(contracts.mm_sell_vol.sum())
                obs.append(dict(snapshot_ET=dt[0].isoformat(),kind=kind,series_rows=len(contracts),
                        mm_buy_contracts=buy,mm_sell_contracts=sell,net_cumulative_contracts=buy-sell,
                        SPY_next5m_RV_pct=100*np.linalg.norm(r[pos:pos+5])))
    assert len(obs)==4
    write("dealer_snapshots",obs)


def quote_depth():
    bands=[]; days=[]
    for row in pd.read_csv(PILOT/"sources.csv").itertuples():
        if "quote" not in row.file:
            continue
        bars,sec=load_bars(row.file,row.sha256)
        t=np.arange(1,390)
        idx=np.searchsorted(sec,60*t,side="left")-1
        size=bars[idx,5]+bars[idx,10]
        assert np.all(idx>=0) and np.all(sec[idx]<60*t) and np.all(size>0)
        logp=price_path(bars,sec,"quote")
        move=1e4*np.abs(logp[60*(t+1)]-logp[60*t])
        contrasts=[]
        for b in range(13):
            mask=t//30==b
            q1,q2=np.quantile(size[mask],[1/3,2/3])
            small=mask&(size<=q1);large=mask&(size>=q2)
            lo,hi=(move[small].mean(),move[large].mean()) if q1<q2 else (np.nan,np.nan)
            bands.append(dict(day=row.file[:8],block=b,lower_cut=q1,upper_cut=q2,
                              shallow_minutes=small.sum() if q1<q2 else 0,deep_minutes=large.sum() if q1<q2 else 0,
                              shallow_abs_move_bp=lo,deep_abs_move_bp=hi))
            contrasts.append(lo-hi)
        days.append(dict(day=row.file[:8],shallow_minus_deep_bp=np.nanmean(contrasts),
                         last_minus_previous_bp=np.nanmean(contrasts[11:13])-np.nanmean(contrasts[9:11])))
    write("quote_bands",bands);write("quote_days",days)
    res=[]
    for k in ["shallow_minus_deep_bp","last_minus_previous_bp"]:
        x=pd.DataFrame(days)[k].dropna().to_numpy()
        n=len(x[x!=0])
        res.append(dict(contrast=k,days=len(x),positive=sum(x>0),negative=sum(x<0),mean_bp=x.mean(),
                        min_bp=min(x),max_bp=max(x),p_sign=binomtest(sum(x>0),n).pvalue if n else 1.))
    for item,adj in zip(res,holm([r["p_sign"] for r in res]),strict=True):item["p_holm"]=adj
    write("quote_summary",res)


def boot_means(arr,rng):
    # Each row is a calendar week. Retain the incomplete-week mask in the resample.
    n=len(arr); runs=10_000
    starts=rng.integers(n,size=(runs,(n+3)//4))
    idx=((starts[...,None]+np.arange(4))%n).reshape(runs,-1)[:,:n]
    return np.nanmean(arr[idx],axis=1)


def calendar(prices):
    launch=pd.Timestamp("2022-11-14")
    rows=[]
    for w in [*range(-26,0),*range(1,27)]:
        start=launch+pd.Timedelta(weeks=w)
        scores=[]
        for day in pd.date_range(start,periods=5):
            r=returns(prices[(prices.index>=day)&(prices.index<day+pd.Timedelta(days=1))])
            if r is None:break
            scores.append([100*np.linalg.norm(r),100*(np.linalg.norm(r[330:])-np.linalg.norm(r[270:330]))])
        valid=len(scores)==5
        z=np.asarray(scores)
        contrast=(z[[1,3]].mean(axis=0)-z[[0,2,4]].mean(axis=0)) if valid else np.full(2,np.nan)
        rows.append(dict(week_offset=w,monday=start.date(),complete=int(valid),
                         day_rv_gap_pp=contrast[0],hour_change_gap_pp=contrast[1]))
    write("calendar_weeks",rows)
    weeks=pd.DataFrame(rows)
    rng=np.random.default_rng(920231)
    res=[]
    for metric in ["day_rv_gap_pp","hour_change_gap_pp"]:
        pre,post=np.split(weeks[metric].to_numpy(),2)
        before=np.nanmean(pre); after=np.nanmean(post); obs=after-before
        draws=boot_means(post,rng)-boot_means(pre,rng)
        assert np.isfinite(draws).all()
        lo,hi=np.quantile(draws,[.025,.975])
        p=(1+np.count_nonzero(np.abs(draws-obs)>=abs(obs)))/(1+len(draws))
        res.append(dict(metric=metric,n_pre=np.isfinite(pre).sum(),n_post=np.isfinite(post).sum(),
                    pre=before,post=after,post_minus_pre=obs,ci_low=lo,ci_high=hi,p=p,
                    placebo_pre_half2_minus_half1=np.nanmean(pre[13:])-np.nanmean(pre[:13])))
    for item,adj in zip(res,holm([r["p"] for r in res]),strict=True):item["p_holm"]=adj
    write("calendar_summary",res)


if __name__=="__main__":
    p=pd.read_csv(_source_file(),usecols=["caldt","open","close"],parse_dates=["caldt"]).set_index("caldt")
    if p.index.has_duplicates: raise ValueError("Duplicate minute")
    options(p)
    quote_depth()
    calendar(p)
