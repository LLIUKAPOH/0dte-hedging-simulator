# OpenAI Codex (https://openai.com/codex/).
"""Prespecified seed-level inference for the six primary mean contrasts. Prepared with OpenAI Codex."""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
SEEDS = np.arange(97_361_000,97_361_256)
BOOTSTRAP_REPS = 20_000
PRIMARY = [
    ("01-replay", None, "H1: natural minus replay", "pp"),
    ("03-price-discovery", None, "price error: active minus frozen", "bp"),
    ("04-volatility", "sigma_h2", "H2: fixed-path sigma minus native", "pp"),
    ("04-volatility", "sigma_h3", "H3 mean: fixed-path sigma minus native", "pp"),
    ("06-threshold", "band_rv5_negative", "RV5: threshold minus timer, short", "pp"),
    ("06-threshold", "band_rv5_positive", "RV5: threshold minus timer, long", "pp"),
]


def run():
    rng = np.random.default_rng(20261203)
    draws = rng.integers(len(SEEDS),size=(BOOTSTRAP_REPS,len(SEEDS)),dtype=np.int16)
    rows=[]
    for section, key, label, unit in PRIMARY:
        with (HERE/section/"primary_seed.csv").open() as f:
            panel = sorted((int(r["seed"]),float(r["value"])) for r in csv.DictReader(f)
                           if key is None or r["contrast"] == key)
        np.testing.assert_array_equal([s for s,_ in panel],SEEDS)
        x = np.array([v for _,v in panel])
        if not np.isfinite(x).all() or np.ptp(x) == 0:
            raise ValueError(section)
        se = x.std(ddof=1)/np.sqrt(len(x))
        half = stats.t.ppf(.975,len(x)-1)*se
        t_stat, p = stats.ttest_1samp(x,0)
        blo,bhi = np.quantile(x[draws].mean(axis=1),[.025,.975])
        rows.append(dict(section=section,contrast=label,unit=unit,n=len(x),
                         mean=x.mean(),median=np.median(x),se=se,t=t_stat,p_raw=p,
                         t_low=x.mean()-half,t_high=x.mean()+half,boot_low=blo,boot_high=bhi,
                         lower=int((x<0).sum()),higher=int((x>0).sum()),ties=int((x==0).sum()),
                         lower_001=int((x<-.01).sum()) if unit=="pp" else "",
                         higher_001=int((x>.01).sum()) if unit=="pp" else ""))
    p = np.array([r["p_raw"] for r in rows])
    order = np.argsort(p,kind="stable")
    adjusted = np.minimum(1,np.maximum.accumulate((len(p)-np.arange(len(p)))*p[order]))
    for i, corrected in zip(order,adjusted):
        rows[i].update(p_holm=corrected,reject_005=bool(corrected<=.05))
    with (HERE/"primary_family.csv").open("w", newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    run()
