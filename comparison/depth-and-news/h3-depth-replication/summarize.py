# OpenAI Codex (https://openai.com/codex/).
"""Analyze fixed-depth replication; exact sign tests and Holm. OpenAI Codex."""
import csv
import sys
import numpy as np
from design import ANCHORS, GRID, HERE, OLD, ROOT, SEEDS

sys.path.insert(0,str(ROOT/"v5"))
from inference import holm, sign_test

def write(name,rows):
    with (HERE/name).open("w",newline="") as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def load():
    panels={}
    for v,grid in GRID.items():
        data={}
        for b in range(4):
            with (HERE/"results"/f"{v}_block{b+1}.csv").open() as f:
                for r in csv.DictReader(f):
                    seed,d=int(r["seed"]),float(r["depth"])
                    key=seed,d
                    if not(seed in SEEDS[b*64:(b+1)*64] and d in grid and r["version"]==v and key not in data):
                        raise ValueError("Unexpected or duplicate row")
                    delta=float(r["delta_pp"])
                    if not np.isclose(delta,float(r["dynamic_rv"])-float(r["frozen_rv"]),rtol=0,atol=1e-14):
                        raise ValueError("Paired difference is inconsistent")
                    data[key]=delta
        panels[v]={d:np.array([data[s,d] for s in SEEDS]) for d in grid}
    return panels

def table(panels,grids,selection):
    rows=[]
    for v,depths in grids.items():
        for d in depths:
            x=panels[v][d][selection]
            s=sign_test(x)
            rows.append(dict(version=v,depth=d,stabilized=s["statistic"],n=s["n"],ties=s["ties"],
                    fraction=s["effect"],ci_low=s["ci95"][0],ci_high=s["ci95"][1],
                    median_delta_pp=s["median_delta_pp"],mean_delta_pp=x.mean(),p=s["p"]))
    for r,adj in zip(rows,holm([r["p"] for r in rows])):
        r.update(p_holm=adj,support=adj<.05)
    return rows

def thresholds(rows):
    out=[]
    for v in GRID:
        sub=[r for r in rows if r["version"]==v]
        for metric,flag in (("majority",lambda r:2*r["stabilized"]>r["n"]),("statistical_support",lambda r:r["support"])):
            idx=next((i for i,r in enumerate(sub) if flag(r)),None)
            out.append(dict(version=v,criterion=metric,first_depth=sub[idx]["depth"] if idx is not None else None,
                            previous_depth=sub[idx-1]["depth"] if idx is not None and idx>0 else None,
                            later_failures=",".join(str(r["depth"]) for r in sub[idx+1:] if not flag(r)) if idx is not None else ""))
    return out

def main():
    panels=load()
    fine=table(panels,GRID,slice(None))
    write("summary.csv",fine)
    anchors=table(panels,{v:[d] for v,d in ANCHORS.items()},slice(None))
    write("anchors.csv",anchors)
    cutoffs=[dict(analysis="fine_256",**r) for r in thresholds(fine)]
    coarse={v:OLD for v in GRID}
    for name,selection in [("old_grid_256",slice(None))]+[(f"block_{i+1}_64",slice(i*64,(i+1)*64)) for i in range(4)]:
        result=table(panels,coarse,selection)
        cutoffs.extend(dict(analysis=name,**r) for r in thresholds(result))
        if name=="old_grid_256":
            write("old_grid_256.csv",result)
    write("cutoffs.csv",cutoffs)

if __name__=="__main__":
    main()
