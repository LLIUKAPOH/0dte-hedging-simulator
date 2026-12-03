# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Complete the depth-by-chartist-flow diagnostic at 10/50/20/20."""
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from population_study import HERE, block


def extra(job):
    label,_ = job
    only_depth = label=="depth_only"
    return block(job,config=dict(population=(10,50,20,20),trend_factor=1 if only_depth else 2.5),
                 depth_scale=.25 if only_depth else 1.)


if __name__=="__main__":
    jobs=[(label,i) for label in ("depth_only","flow_only") for i in range(0,256,64)]
    with ProcessPoolExecutor(4) as pool:
        rows=[row for group in pool.map(extra,jobs) for row in group]
    core=pd.read_csv(HERE/"pairs.csv.gz")
    new=pd.DataFrame(rows,columns=core.columns)
    new.to_csv(HERE/"composition_extra_pairs.csv.gz",index=False)
    selected=pd.concat([new,core[core.scenario.isin(["mix10_50","mix10_50_normalized"])]])
    table=[]
    for (label,step),g in selected.groupby(["scenario","step"]):
        w=g.assign(effect=g.active-g.fixed).pivot(index="seed",columns=["gamma","depth","window"],values="effect")
        assert len(w)==256 and not w.isna().any().any()
        h1=w[-1,.5,"day"]-w[-1,2.,"day"]
        h2=(w[-1,.5,"last"]-w[-1,.5,"previous"])-(w[-1,2.,"last"]-w[-1,2.,"previous"])
        h3=w[1,1.,"day"]
        table.append((label,step,h1.mean(),h2.mean(),(h3<0).sum(),h3.mean()))
    pd.DataFrame(table,columns=["scenario","step","H1","H2","H3_lower","H3_mean_rv_pp"]).to_csv(HERE/"composition.csv",index=False)
