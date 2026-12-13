# OpenAI Codex (https://openai.com/codex/).
"""Count-matched hedge-band experiment on baseline v5. Prepared with OpenAI Codex."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"04-volatility"))
from hedge_rules import SEEDS, _tapes, activity, paired_summary, reference_audit, session_rv, simulate

TRAIN = tuple(range(97_360_000, 97_360_128))
GRID = (0., 1., 2., 4., 8., 16., 32., 64., 128., 256., 650.)


def fit():
    if set(TRAIN).intersection(SEEDS):
        raise ValueError("Training and evaluation seeds overlap")
    tape = _tapes(TRAIN)
    chosen, records, train_counts = {}, [], []
    for sign in (-1, 1):
        timer = activity(simulate(tape, 1, sign, schedule="timer3"))[0]
        target = timer.mean()
        tested = {}
        def evaluate(band):
            if band not in tested:
                path = simulate(tape, 1, sign, schedule="threshold", threshold=band)
                counts = activity(path)[0]
                tested[band] = counts.mean() - target
                records.append(dict(gamma=sign, band=band, train_timer=target, train_band=counts.mean(),
                                    diff=tested[band]))
                train_counts.append(pd.DataFrame(dict(seed=TRAIN, gamma=sign, band=band,
                                                      train_timer=timer, train_band=counts)))
            return tested[band]
        for band in GRID:
            evaluate(band)
        for _ in range(10):
            ordered = sorted(tested)
            brackets = [(a,b) for a,b in zip(ordered, ordered[1:]) if tested[a] * tested[b] < 0]
            if not brackets or any(v==0 for v in tested.values()):
                break
            a, b = min(brackets, key=lambda ab:(min(abs(tested[ab[0]]), abs(tested[ab[1]])), ab[0]))
            evaluate((a+b)/2)
        best = min(tested, key=lambda b: (abs(tested[b]), b))
        chosen[str(sign)] = best
    pd.DataFrame(records).to_csv(HERE/"calibration.csv", index=False)
    pd.concat(train_counts, ignore_index=True).to_csv(HERE/"calibration_counts.csv.gz", index=False,
                                                      compression={"method":"gzip","mtime":0})
    state = dict(seeds=[TRAIN[0], TRAIN[-1]], bands=chosen, calibration_sha256=
                 hashlib.sha256((HERE/"calibration.csv").read_bytes()).hexdigest())
    (HERE/"locked_bands.json").write_text(json.dumps(state, indent=2)+"\n")


def evaluate():
    state = json.loads((HERE/"locked_bands.json").read_text())
    assert state["calibration_sha256"] == hashlib.sha256((HERE/"calibration.csv").read_bytes()).hexdigest()
    assert state["seeds"] == [TRAIN[0], TRAIN[-1]]
    audit = reference_audit((0, 3))
    tapes = _tapes(SEEDS)
    primary, pairs, contrasts, levels = [], [], [], []
    for sign in (-1, 1):
        modes = {}
        for mode in ("fixed", "timer3", "threshold"):
            band = state["bands"][str(sign)] if mode=="threshold" else None
            run = simulate(tapes, 1, sign, schedule=mode, threshold=band)
            n, turnover, error = activity(run)
            modes[mode] = pd.DataFrame(dict(seed=SEEDS, trades=n, turnover=turnover, residual=error,
                                            rv1=session_rv(run, 1), rv5=session_rv(run, 5))).set_index("seed")
            pairs.append(modes[mode].assign(gamma=sign, schedule=mode).reset_index())
            for name in modes[mode]:
                levels.append(dict(gamma=sign, schedule=mode, measure=name, **paired_summary(modes[mode][name])))
        for name in modes["timer3"]:
            d = modes["threshold"][name] - modes["timer3"][name]
            row = dict(gamma=sign, contrast="threshold-timer3", measure=name, **paired_summary(d))
            if name in ("rv1", "rv5"):
                row.update(lower_001=int((d < -.01).sum()), higher_001=int((d > .01).sum()))
            contrasts.append(row)
            if name in ("rv1", "rv5"):
                for mode in ("timer3","threshold"):
                    y = modes[mode][name] - modes["fixed"][name]
                    contrasts.append(dict(gamma=sign, contrast=mode+"-fixed", measure=name, lower_001=int((y < -.01).sum()),
                                          higher_001=int((y > .01).sum()), **paired_summary(y)))
            if name == "rv5":
                primary.append(pd.DataFrame(dict(seed=SEEDS, contrast="band_rv5_"+("negative" if sign<0 else "positive"),
                                                 value=d.values)))
        a = modes["threshold"]["trades"].mean()
        b = modes["timer3"]["trades"].mean()
        audit.append(dict(sign=sign, threshold=state["bands"][str(sign)], trade_relative_difference=a/b-1,
                          within_tolerance=bool(abs(a/b-1)<=.05)))
    pd.concat(pairs, ignore_index=True).to_csv(HERE / "pairs.csv.gz", index=False,
                                               compression={"method":"gzip","mtime":0})
    pd.DataFrame(levels).to_csv(HERE / "levels.csv", index=False)
    pd.DataFrame(contrasts).to_csv(HERE / "changes.csv", index=False)
    pd.concat(primary, ignore_index=True).to_csv(HERE / "primary_seed.csv", index=False)
    (HERE/"audit.json").write_text(json.dumps(audit, indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["fit","evaluate"])
    args = parser.parse_args()
    (fit if args.action=="fit" else evaluate)()
