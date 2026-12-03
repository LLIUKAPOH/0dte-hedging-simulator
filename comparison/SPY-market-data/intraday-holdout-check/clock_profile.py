# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""One pre-specified clock-profile adjustment, fitted only on Q2."""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]/"hypothesis-checks/spy-recalibrated"
sys.path.insert(0,str(STUDY))
from paths import TRAIN, paths, tapes
from data_audit import load_period

ORIGINAL = json.loads((STUDY/"intraday_fit.json").read_text())["params"]
UNIT = (1.,1.,1.)
EVAL = tuple(range(93600000,93600512))


def variance_shares(grid):
    sq = np.square(grid.reshape(-1,390))
    fractions = sq/sq.sum(axis=1,keepdims=True)
    return fractions.reshape(-1,13,30).sum(axis=2).mean(axis=0)


def day_rv(grid):
    return 100*np.sqrt((grid**2).sum(axis=-1)).mean()


def make_tapes(params,seeds,multipliers):
    news,clients = tapes(params,seeds)
    if tuple(multipliers)==UNIT:
        return news,clients
    clock = np.repeat(multipliers,[30,330,30])
    return news*clock,clients*clock


def sim(params,seeds,multipliers=UNIT):
    return paths(make_tapes(params,seeds,multipliers),params,1,0,0)


def train():
    target,_ = load_period("2023Q2")
    original = sim(ORIGINAL,TRAIN)
    def groups(grid):
        s = variance_shares(grid)
        return np.array([s[0],s[1:-1].sum(),s[-1]])
    emp,model = groups(target),groups(original)
    trigger = bool(np.max(np.abs((emp-model)[[0,2]]))>=.03)
    factors = np.power(emp/model,.25) if trigger else np.array(UNIT)
    params = ORIGINAL.copy()
    if trigger:
        params["minute_sigma"] *= day_rv(target)/day_rv(sim(params,TRAIN,factors))
    proposed = sim(params,TRAIN,factors)
    assert abs(day_rv(target)-day_rv(proposed))<1e-7
    result = dict(adjustment_triggered=trigger,groups=["first_30","middle_330","last_30"],
                  training_quarter="2023Q2",target_shares=emp.tolist(),original_shares=model.tolist(),
                  trial_shares=groups(proposed).tolist(),params=params,multipliers=factors.tolist())
    (HERE/"training.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


if __name__=="__main__":
    print(train())
