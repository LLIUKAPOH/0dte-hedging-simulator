# OpenAI Codex (https://openai.com/codex/).
"""Paired research runs and artifact generation. Code: OpenAI Codex, 2026-11-22."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from inference import holm, mean_interval, paired_mean_test, realized_vols, sign_test
from market import simulate_batch
from support.validation import facts
from settings import fitted, RESPONSE_HASH

ROOT=Path(__file__).resolve().parent
DEPTHS=(.5,.75,1.,1.5,2.)
SEEDS=list(range(20261122,20261186))

def write_rows(path, rows):
    with path.open("w",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def charts(rows, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(11,4.7),layout="constrained")
    for ax,window,title in zip(axes,("day","hour_change"),("За весь день","Последний час минус предыдущий")):
        for sign,color,label in [(-1,"#b74732","Отрицательная гамма"),(1,"#21649b","Положительная гамма")]:
            points=[r for r in rows if r["gamma"]==sign and r["window"]==window]
            ax.plot(DEPTHS,[r["mean_pp"] for r in points],color=color,marker="o",label=label)
            ax.fill_between(DEPTHS,[r["ci95_low"] for r in points],[r["ci95_high"] for r in points],alpha=.16,color=color)
        ax.axhline(0,color="black",lw=.8)
        ax.set(title=title,xlabel="Глубина рынка (× базовая)",ylabel="Эффект ребалансировки, п.п.")
        ax.set_xticks(DEPTHS)
        ax.legend(fontsize=8)
    fig.suptitle("Разность волатильности в парных прогонах · 95% интервалы")
    fig.savefig(output/"effects.png",dpi=170)
    plt.close(fig)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,default=ROOT/"results")
    args=ap.parse_args()
    dest=args.output
    dest.mkdir(parents=True,exist_ok=True)
    cal=json.loads((ROOT/"data/calibration.json").read_text())
    fit,volatility_model,news_pass=fitted()
    sigma=fit["minute_sigma"]
    def run(depth,sign,dynamic,version=3):
        return simulate_batch(SEEDS,depth,sign,dynamic,sigma,version,
                              seasonality=fit["seasonality"],volatility_model=volatility_model,news_pass=news_pass)
    def summary(name,grid):
        return dict(market=name,**facts(grid,sigma))
    real=json.loads((ROOT/"data/new_period_facts.json").read_text())
    reality=[dict(market="SPY_Q1_2023",**{k:v for k,v in real["facts"].items() if k not in ("daily_rv_cv","fraction_above_3_own_sigma","fraction_above_3_day_sigma")}),
             summary("underlying_only",run(1,0,False,1)["returns"])]
    observations, sensitivity, effects = [],[],{}
    max_cash=max_shares=0.
    for depth in DEPTHS:
        for sign in (-1,1):
            modes=[]
            for dynamic in (False,True):
                batch=run(depth,sign,dynamic)
                returns=batch["returns"]
                if not np.isfinite(returns).all():
                    raise ArithmeticError("nonfinite returns")
                max_cash=max(max_cash,float(batch["cash_error"].max()))
                max_shares=max(max_shares,float(batch["shares_error"].max()))
                if max_cash>1e-4 or max_shares>1e-6:
                    raise ArithmeticError("ledger conservation failed")
                if depth==1 and dynamic:
                    reality.append(summary(f"dynamic_gamma_{sign}",returns))
                v=realized_vols(returns)
                v["hour_change"]=v["last"]-v["previous"]
                modes.append(v)
                tails=(returns<cal["tail_threshold"]).mean(axis=(1,2))
                hedge=np.abs(batch["hedge_flow"]).mean(axis=(1,2))
                for i,seed in enumerate(SEEDS):
                    observations.append(dict(seed=seed,depth=depth,gamma=sign,dynamic=int(dynamic),
                        **{k:arr[i] for k,arr in v.items()},left_tail_fraction=tails[i],mean_abs_net_hedge_shares=hedge[i]))
            diffs={k:modes[1][k]-modes[0][k] for k in modes[0]}
            effects[depth,sign]=diffs
            for window,x in diffs.items():
                mean,lo,hi=mean_interval(x)
                sensitivity.append(dict(depth=depth,gamma=sign,window=window,mean_pp=mean,ci95_low=lo,ci95_high=hi))
    tests={}
    for label,key in [("H1_day","day"),("H2_last_hour","hour_change")]:
        tests[label]=paired_mean_test(effects[.5,-1][key]-effects[2.,-1][key])
    tests["H3_positive_gamma"]=sign_test(effects[1.,1]["day"])
    for row,p in zip(tests.values(),holm([row["p"] for row in tests.values()])):
        row.update(p_holm=p,reject=p<.05)
    write_rows(dest/"replications.csv",observations)
    write_rows(dest/"sensitivity.csv",sensitivity)
    write_rows(dest/"market_comparison.csv",reality)
    meta=dict(response_fit_sha256=RESPONSE_HASH,news_pass=news_pass,volatility_model=volatility_model,tests=tests,replications_per_configuration=len(SEEDS),configurations=20,
              max_cash_error=max_cash,max_share_error=max_shares)
    (dest/"tests.json").write_text(json.dumps(meta,indent=2,allow_nan=False)+"\n")
    charts(sensitivity,dest)
    print(json.dumps(tests,indent=2))

if __name__=="__main__":
    main()
