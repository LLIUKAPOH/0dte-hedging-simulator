"""Cross-check archived experiments on common seeds. OpenAI Codex (https://openai.com/codex/)."""
import hashlib
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

HERE = Path(__file__).resolve().parent
SEEDS = list(range(97_361_000,97_361_256))


def frame(section, name):
    return pd.read_csv(HERE/section/name)


def by_seed(table, column, **where):
    for name, value in where.items():
        table = table[table[name] == value]
    series = table.set_index("seed")[column].sort_index()
    assert list(series.index) == SEEDS, where
    return series


def main():
    recorded = {}
    for line in (HERE/"baseline.sha256").read_text().splitlines():
        expected, name = line.split("  ", 1)
        recorded[name] = expected
    # Commit 0ddc8d2 includes the Codex attribution in two module docstrings.
    published = recorded | {
        "../../../v5/market.py": "c25335a078015b145045265c1e010b3fa30c4b4e98c7cd8ac26e675b346b7bf4",
        "../../../v5/settings.py": "bfe4cde3391cb0154e62023fa42cc69be8f9ade980c604db37e5444ef10a482d",
    }
    # Pin the full submission snapshots separately. The archived manifest
    # must continue to identify the original experiment without modification.
    submission = published | {
        "../../hedge-frequency-and-rv/h3-rv-depth/Depth and hedging.html":
            "a92151a6c7eb21df7ddd8ae0c93055ebc5ca36b5b97fc10da55fdb517898d63b",
    }
    # The local copy uses attribution comments instead of module docstrings.
    local_submission = submission | {
        "../../../v5/market.py": "54c89225676ccbe5207d16e51fa9b40a9578757b167a91d7165d370bab3403b2",
        "../../../v5/settings.py": "37170e3767ed91019d5dc597eb4d41fa56781cb70d149e28e5aff5cce26bcab1",
    }
    # English documentation, source credits and translated labels. Keep all archived digests.
    english_snapshot = recorded | {
        "PLAN.md": "1257f693d850b52e23b2b3f6e61cfd1231ff416c03084ddb8dc24b67e8321d86",
        "../../../v5/market.py": "fb1933215fcba3ee4bf3dd81799c5432d685255a5f01daa3daf9e7f7be364674",
        "../../../v5/settings.py": "8a87468147bd89bf52728d0fd763beadba45cce99d877b9096c16d40e3bade6e",
        "../../hedge-frequency-and-rv/h3-rv-depth/Depth and hedging.html": "c9f3b1e84936b5af788eeb124f2b6ee67a7186a8260203ddfc5eade0f2513244",
    }
    observed = {name: hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in recorded}
    if observed not in (recorded, published, submission, local_submission, english_snapshot):
        changed = [name for name in observed if observed[name] != recorded[name]]
        raise ValueError(f"Unrecognized baseline snapshot. Differences from the study: {changed}")
    one = frame("01-replay","pairs.csv")
    two = frame("02-short-auction","rv_pairs.csv.gz")
    three = frame("03-price-discovery","day_pairs.csv")
    four = frame("04-volatility","pairs.csv.gz")
    six = frame("06-threshold","pairs.csv.gz")
    diffs = []
    def compare(x,y):
        diffs.extend(np.abs(x.to_numpy()-y.to_numpy()))
    for k in (1,5):
        for d in (.5,1.,2.):
            for mode, name in (("lag","natural"),("fixed","fixed")):
                compare(by_seed(two,"rv",step=k,window="day",path=mode,depth=d),
                        by_seed(one,name,rv_step=k,depth=d))
                if d != 1.:
                    for w, col in (("day","day"),("prev","previous"),("last","last")):
                        compare(by_seed(two,"rv",step=k,window=w,path=mode,depth=d),
                                by_seed(four,col,rv_step=k,signal="native" if mode=="lag" else "fixed",depth=d))
        for g in (-1,1):
            for mode, name in (("timer3","active"),("fixed","fixed")):
                compare(by_seed(three,name,gamma=g,hedge=3,metric=f"rv{k}_pp"),
                        by_seed(six,f"rv{k}",gamma=g,schedule=mode))
        for mode,name in (("fixed","fixed"),("native","active")):
            compare(by_seed(three,name,gamma=1,hedge=1,metric=f"rv{k}_pp"),
                    by_seed(four,"day",rv_step=k,signal=mode,depth=1.))
    maximum = float(np.max(diffs))
    if maximum>1e-9:
        raise AssertionError(f"Baseline mismatch {maximum}")
    def replay(d):
        return by_seed(one,"natural",rv_step=1,depth=d)-by_seed(one,"replay",rv_step=1,depth=d)
    def sigma(d,w):
        return by_seed(four,w,rv_step=1,depth=d,signal="shared")-by_seed(four,w,rv_step=1,depth=d,signal="native")
    def threshold(g):
        return by_seed(six,"rv5",gamma=g,schedule="threshold")-by_seed(six,"rv5",gamma=g,schedule="timer3")
    price = three.query("gamma==1 and hedge==3 and metric=='mae_bp'")
    primaries = [replay(.5)-replay(2.), by_seed(price,"active")-by_seed(price,"fixed"),
                 sigma(.5,"last")-sigma(.5,"previous")-sigma(2.,"last")+sigma(2.,"previous"),
                 sigma(1.,"day"),threshold(-1),threshold(1)]
    reported = pd.read_csv(HERE/"primary_family.csv")
    pvals = []
    keys = [None,None,"sigma_h2","sigma_h3","band_rv5_negative","band_rv5_positive"]
    for (_, row), v, key in zip(reported.iterrows(),primaries,keys,strict=True):
        saved = frame(row.section,"primary_seed.csv")
        expected = by_seed(saved,"value",**({"contrast":key} if key else {}))
        np.testing.assert_allclose(v,expected,atol=2e-13,rtol=0)
        n=len(v)
        se=v.std()/np.sqrt(n)
        m=v.mean()
        lo,hi=t.interval(.95,n-1,loc=m,scale=se)
        pval = 2*t.sf(abs(m/se), n-1)
        np.testing.assert_allclose([m,lo,hi],[row["mean"],row.t_low,row.t_high],atol=2e-13,rtol=0)
        np.testing.assert_allclose(pval,row.p_raw,atol=0,rtol=1e-10)
        assert ((v<0).sum(),(v>0).sum()) == (row.lower,row.higher)
        pvals.append(pval)
    # Exact closed testing of all 63 intersection hypotheses with Bonferroni local tests.
    adjusted = np.zeros(len(pvals))
    for k in range(1,len(pvals)+1):
        for subset in combinations(range(len(pvals)),k):
            local=min(1.,k*min(pvals[i] for i in subset))
            for i in subset:
                adjusted[i]=max(adjusted[i],local)
    np.testing.assert_allclose(adjusted,reported.p_holm,atol=0,rtol=1e-10)
    audit=dict(baseline_values_compared=len(diffs),maximum_absolute_difference_pp=maximum,
               primary_seed_contrasts_reconstructed=len(primaries)*len(SEEDS),
               holm_intersection_hypotheses_verified=2**len(primaries)-1,
               checksums_verified=True)
    (HERE/"cross_check.json").write_text(json.dumps(audit,indent=2)+"\n")
    print(audit)


if __name__=="__main__":
    main()
