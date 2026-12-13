# OpenAI Codex (https://openai.com/codex/).
"""H3: matched 2x2 intervention on frozen public-news inputs. OpenAI Codex."""
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
RELEASE = HERE.parents[2] / "v5"
sys.path.insert(0, str(RELEASE))
from settings import fitted
from market import simulate_batch
from inference import holm, realized_vols

SEEDS = list(range(20261122, 20261186))
SIMPLE_PAIRS = (
    ("reaction_at_old_amplitude", "v4", "reaction_only"),
    ("amplitude_at_old_reaction", "v4", "amplitude_only"),
    ("reaction_at_new_amplitude", "amplitude_only", "v5"),
    ("amplitude_at_new_reaction", "reaction_only", "v5"),
)


def paired_stabilization(before, after):
    """Compare strict stabilization on the same seeds, with an exact McNemar test."""
    before, after = np.asarray(before, dtype=float), np.asarray(after, dtype=float)
    if before.ndim != 1 or before.shape != after.shape or before.size == 0:
        raise ValueError("expected aligned, nonempty one-dimensional pairs")
    if not (np.isfinite(before).all() and np.isfinite(after).all()):
        raise ValueError("nonfinite paired RV difference")
    baseline, changed = before < 0, after < 0
    gain = int(np.sum(~baseline & changed))
    loss = int(np.sum(baseline & ~changed))
    n = before.size
    p = binomtest(gain, gain + loss, .5).pvalue if gain + loss else 1.
    # Two 97.5% exact binomial intervals cover both discordance probabilities
    # with probability >=95% (Bonferroni), even when no discordance is observed.
    gain_ci = binomtest(gain, n).proportion_ci(.975, method="exact")
    loss_ci = binomtest(loss, n).proportion_ci(.975, method="exact")
    return dict(n=n, gained=gain, lost=loss, concordant=n-gain-loss,
                difference_pp=100*(gain-loss)/n,
                conservative_ci95_low_pp=100*(gain_ci.low-loss_ci.high),
                conservative_ci95_high_pp=100*(gain_ci.high-loss_ci.low), p_exact=p)


def adjust_pair_table(rows):
    for row, p_holm in zip(rows, holm([row["p_exact"] for row in rows]), strict=True):
        row.update(holm_family_size=len(rows), p_holm=p_holm)


def bootstrap_label(paired):
    if np.all(paired == paired[0]):
        return "descriptive_seed_bootstrap_constant_in_sample"
    return "descriptive_seed_bootstrap"

def save(name, rows):
    with (HERE/name).open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def archived_days(label, dynamic):
    directory = "reference_v4" if label=="v4" else "results"
    with (RELEASE/directory/"replications.csv").open() as f:
        values = {int(row["seed"]):float(row["day"]) for row in csv.DictReader(f)
                  if float(row["depth"])==1 and int(row["gamma"])==1 and int(row["dynamic"])==dynamic}
    assert set(values)==set(SEEDS)
    return [values[s] for s in SEEDS]

def stats_for(frozen, dynamic):
    r0, r1 = frozen["returns"], dynamic["returns"]
    h = dynamic["hedge"]  # direct contribution of dealers' orders to this auction's log-return
    other = r1-h
    denom = np.sqrt((r1*r1).sum(axis=-1)) + np.sqrt((r0*r0).sum(axis=-1))
    def to_pp(term):
        return (100*term.sum(axis=-1)/denom).mean(axis=-1)
    static = realized_vols(r0)["day"]
    active = realized_vols(r1)["day"]
    result = dict(frozen_rv=static, dynamic_rv=active, delta=active-static,
                  flow_alignment=to_pp(2*other*h), flow_square=to_pp(h*h),
                  path_feedback=to_pp(other*other-r0*r0))
    np.testing.assert_allclose(result["flow_alignment"]+result["flow_square"]+result["path_feedback"],
                               result["delta"],atol=1e-12,rtol=0)
    return result

def main():
    fit, new, w = fitted()
    old = fit["volatility_model"]
    cases = [("v4",0.,old),("reaction_only",w,old),("amplitude_only",0.,new),("v5",w,new)]
    rows, summaries, contrasts = [],[],[]
    all_stats={}
    for label, reaction, model in cases:
        f,d = [simulate_batch(SEEDS,1,1,rebalance,fit["minute_sigma"],version=3,
                              seasonality=fit["seasonality"],volatility_model=model,
                              news_pass=reaction,audit=True) for rebalance in (False,True)]
        stats=stats_for(f,d)
        if label in ("v4","v5"):
            for dyn,k in enumerate(("frozen_rv","dynamic_rv")):
                np.testing.assert_allclose(stats[k], archived_days(label,dyn),rtol=0,atol=1e-12)
        for i,seed in enumerate(SEEDS):
            rows.append(dict(case=label,seed=seed,**{k:v[i] for k,v in stats.items()}))
        effect=stats["delta"]
        assert np.all(np.isfinite(effect))
        acf=np.corrcoef(f["returns"][...,:-1].ravel(),f["returns"][...,1:].ravel())[0,1]
        summaries.append(dict(case=label,news_pass=reaction,amplitude=model["news_scale"],
                              stabilized=int(np.sum(effect<0)),median_delta=np.median(effect),frozen_acf1=acf,
                              **{k:v.mean() for k,v in stats.items()}))
        all_stats[label]=effect
    save("seeds.csv",rows)
    save("summary.csv",summaries)
    names=[name for name,_,_ in cases]
    values=np.stack([all_stats[name] for name in names])
    draw=np.random.default_rng(20261122).integers(0,len(SEEDS),size=(20000,len(SEEDS)))
    for name,weight in [
            ("reaction_at_old_amplitude",[-1,1,0,0]),("amplitude_at_old_reaction",[-1,0,1,0]),
            ("reaction_at_new_amplitude",[0,0,-1,1]),("amplitude_at_new_reaction",[0,-1,0,1]),
            ("both_minus_v4",[-1,0,0,1]),("interaction",[1,-1,-1,1])]:
        for field,grid in [("mean_delta_rv_pp",values),("stabilization_share_pp",100*(values<0))]:
            block=np.asarray(weight)@grid
            ci=np.quantile(block[draw].mean(axis=1),[.025,.975])
            contrasts.append(dict(contrast=name,metric=field,estimate=block.mean(),ci_low=ci[0],ci_high=ci[1],
                                  interval_method=bootstrap_label(block)))
    save("contrasts.csv",contrasts)
    pairs = [dict(contrast=name, before=before, after=after,
                  **paired_stabilization(all_stats[before], all_stats[after]))
             for name, before, after in (*SIMPLE_PAIRS, ("both_minus_v4", "v4", "v5"))]
    adjust_pair_table(pairs)
    save("exact_pairs.csv", pairs)
    patterns,counts=np.unique((values.T<0).astype(int),axis=0,return_counts=True)
    save("transitions.csv",[dict(zip(names,p.tolist()),n=n) for p,n in zip(patterns,counts)])
if __name__=="__main__":
    main()
