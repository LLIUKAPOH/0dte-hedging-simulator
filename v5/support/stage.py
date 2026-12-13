# OpenAI Codex (https://openai.com/codex/).
"""Replay a version with per-minute audit output. Generated with OpenAI Codex, 2026-11-22."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
import sys

# Allow direct execution from the support directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from market import simulate
from settings import fitted


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth",type=float,default=1.)
    parser.add_argument("--gamma",type=int,choices=(-1,0,1),default=-1)
    parser.add_argument("--freeze-hedge",action="store_true")
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    fit,model,news_pass=fitted()
    profile=dict(version=3,depth=args.depth,gamma_sign=args.gamma,rebalance=not args.freeze_hedge,volatility_model=model,news_pass=news_pass)
    out=simulate(args.seed,minute_sigma=fit["minute_sigma"],seasonality=fit["seasonality"],**profile)
    if args.output:
        cols=["returns","prices","volume","hedge_flow","log_moneyness"]
        with args.output.open("w",newline="") as file:
            writer=csv.writer(file)
            writer.writerow(["day","minute",*cols])
            for d in range(3):
                for m in range(390):
                    writer.writerow([d+1,m,*[out[k][d,m] for k in cols]])
    print(json.dumps(dict(profile=profile,mean_daily_rv_pct=float(100*np.sqrt((out["returns"]**2).sum(axis=1)).mean()),
                          daily_dealer_pnl=out["dealer_pnl"].tolist(),max_cash_error=float(out["cash_error"])),indent=2))
if __name__=="__main__":
    main()
