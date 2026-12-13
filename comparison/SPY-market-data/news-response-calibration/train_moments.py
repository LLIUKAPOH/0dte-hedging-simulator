# OpenAI Codex (https://openai.com/codex/).
"""Rebuild the two training targets from pinned SPY data; OpenAI Codex."""
import argparse
import json
import numpy as np
from pathlib import Path
from training_source import download_archive, sessions_from_archive

ROOT = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument('--archive',type=Path,default=ROOT/'.cache/stocks_sample_2022H2.zip')
if __name__=='__main__':
    archive=p.parse_args().archive
    if not archive.exists():
        download_archive(archive)
    days,_=sessions_from_archive(archive)
    days={k:v for k,v in days.items() if '2022-07-01'<=k<='2022-09-30'}
    x=np.asarray(list(days.values()))
    assert x.shape==(64,390)
    obj=dict(start=min(days),end=max(days),days=len(x),rms=float(np.sqrt(np.mean(x*x))),
             acf1=float(np.corrcoef(x[:,:-1].ravel(),x[:,1:].ravel())[0,1]))
    (ROOT/'training_targets.json').write_text(json.dumps(obj,indent=2)+'\n')
