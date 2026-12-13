"""Exact buyer counts in v5. Code prepared with OpenAI Codex (https://openai.com/codex/)."""
from pathlib import Path
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'mixed-dealer-gamma'))
from run import simulate_batch, audit, params, WEIGHTS, rv, STEPS, validate
SOURCE = HERE.parents[1] / 'hedge-frequency-and-rv/h3-schedule-grid-replication'
SEEDS = np.arange(48_000_000,48_000_256)
DEPTHS = (0.5, 1., 2., 6.)
COUNTS = (0,5,10,15,20)
WINDOWS = {'day':slice(None), 'previous':slice(270,330), 'last':slice(330,390)}
FIELDS = ['depth','buyers','window','step','clock']
EPS = 1e-12

def ranks():
    return np.array([np.random.default_rng(np.random.SeedSequence(int(seed),spawn_key=(79,)))
                     .random(20).argsort().argsort() for seed in SEEDS])

def batch(job):
    depth, start = job
    idx = slice(start, start+64)
    seeds = SEEDS[idx]
    orders = ranks()[idx]
    result = []
    for buyers in COUNTS:
        signs = np.where(orders < buyers,1,-1)
        assert np.all((signs==1).sum(axis=1)==buyers)
        cells = {(w,k,c):{} for w in WINDOWS for k in STEPS for c in ('open','pooled')}
        for h in (0,*STEPS):
            out = simulate_batch(seeds, **params(depth,1.),rebalance=bool(h),
                                 hedge_every=h or 1, dealer_signs=signs)
            audit(out)
            ret = out['returns']
            assert ret.shape==(len(seeds),3,390)
            off = np.arange(390)%h != 0 if h else np.ones(390,dtype=bool)
            assert not out['gross_flow'][:,:,off].any()
            if h==0:
                if buyers==0:
                    frozen = ret.copy()
                np.testing.assert_array_equal(ret, frozen)
            for w,window in WINDOWS.items():
                for k in STEPS:
                    a,b = rv(ret[:,:,window],k)
                    if k==1:
                        np.testing.assert_array_equal(a,b)
                    for clock, values in [('open',a),('pooled',b)]:
                        cells[w,k,clock]['rv_'+str(h)] = values
        for (w,k,clock), columns in cells.items():
            result.append(pd.DataFrame(dict(depth=depth,buyers=buyers,window=w,step=k,
                                            clock=clock,seed=seeds,**columns)))
    return pd.concat(result,ignore_index=True)

def summarize(panel):
    assert len(panel)==len(DEPTHS)*len(COUNTS)*len(WINDOWS)*len(STEPS)*2*len(SEEDS)
    assert not panel.duplicated(FIELDS+['seed']).any()
    assert np.isfinite(panel.select_dtypes('number')).all().all()
    assert set(panel.seed)==set(SEEDS)
    pure = panel[(panel.window=='day')&panel.buyers.isin((0,20))].copy()
    pure['gamma'] = np.where(pure.buyers==0,-1,1)
    check = pd.read_csv(SOURCE/'pairs.csv').rename(columns={'rv_minutes':'step','rv_frozen':'rv_0'})
    keys = ['depth','gamma','step','clock','seed']
    names = ['rv_'+str(h) for h in (0,*STEPS)]
    baseline = check[check.depth.isin(DEPTHS)].set_index(keys)[names].sort_index()
    actual = pure.set_index(keys)[names].sort_index()
    assert actual.index.equals(baseline.index)
    np.testing.assert_allclose(actual,baseline,atol=1e-11,rtol=0)
    print('Checked',actual.size,'reference RVs',flush=True)
    result = []
    for key,group in panel.groupby(FIELDS):
        assert len(group)==256
        for h in STEPS:
            active = group['rv_'+str(h)]
            delta = active-group.rv_0
            result.append(dict(zip(FIELDS,key),hedge=h,mean_pp=delta.mean(),
                               lower=(delta < -EPS).sum(),higher=(delta > EPS).sum(),
                               ties=(delta.abs() <= EPS).sum(),n=len(group),
                               rv=active.mean(),fixed=group.rv_0.mean()))
    result=pd.DataFrame(result)
    assert (result.lower+result.higher+result.ties==256).all()
    assert len(result)==1920
    ref = pd.read_csv(SOURCE/'summary.csv')
    for row in ref[ref.depth.isin(DEPTHS)].itertuples():
        cell=result[(result.window=='day')&(result.buyers==(20 if row.gamma==1 else 0))&
                    (result.depth==row.depth)&(result.step==row.rv_minutes)&
                    (result.clock==row.clock)&(result.hedge==row.hedge)].iloc[0]
        assert abs(cell.mean_pp-row.mean_pp)<EPS
        assert (cell.lower,cell.higher,cell.ties)==(row.wins,row.losses,row.ties)
    return result

def dealer_positions():
    order = ranks()
    frames = []
    for n in COUNTS:
        signs = np.where(order < n, 1, -1)
        pos = pd.DataFrame(signs, columns=[f"dealer{i + 1}" for i in range(20)])
        pos.insert(0, "seed", SEEDS)
        pos.insert(1, "buyers", n)
        pos.insert(2, "net_fraction", signs @ WEIGHTS)
        frames.append(pos)
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify archived results without overwriting them")
    args = parser.parse_args()
    positions = dealer_positions()
    if args.check:
        pd.testing.assert_frame_equal(positions, pd.read_csv(HERE / "positions.csv"),
                                     check_dtype=False, rtol=0, atol=1e-14)
        result = summarize(pd.read_csv(HERE / "pairs.csv.gz"))
        pd.testing.assert_frame_equal(result, pd.read_csv(HERE / "summary.csv"),
                                     check_dtype=False, rtol=1e-12, atol=1e-12)
        print("Verified all 1,280 dealer assignments and 1,920 contrasts.")
    else:
        validate()
        jobs = [(d, i) for d in DEPTHS for i in range(0, len(SEEDS), 64)]
        parts = []
        with ProcessPoolExecutor(max_workers=4) as workers:
            for i, part in enumerate(workers.map(batch, jobs)):
                parts.append(part)
                print(i + 1, "/", len(jobs), flush=True)
        panel = pd.concat(parts, ignore_index=True)
        summary = summarize(panel)
        positions.to_csv(HERE / "positions.csv", index=False)
        panel.to_csv(HERE / "pairs.csv.gz", index=False,
                     compression={"method": "gzip", "compresslevel": 4, "mtime": 0})
        summary.to_csv(HERE / "summary.csv", index=False, float_format="%.13g")
