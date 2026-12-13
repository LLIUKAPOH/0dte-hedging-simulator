# OpenAI Codex (https://openai.com/codex/).
"""Substitute only the volatility available to the option dealer. Prepared with OpenAI Codex."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from hedge_rules import SEEDS, _tapes, paired_summary, reference_audit, session_rv, simulate

HERE = Path(__file__).resolve().parent
WINDOWS = {"day":slice(None), "previous":slice(270, 330), "last":slice(330, 390)}


def main():
    audit = reference_audit((0, 1))
    rows = []
    tapes = _tapes(SEEDS)
    for depth, sign in ((.5, -1), (2., -1), (1., 1)):
        control = simulate(tapes, depth, sign, schedule="fixed")
        for mode in ("fixed", "native", "shared", "opening"):
            if mode == "fixed":
                run = control
            else:
                run = simulate(tapes, depth, sign, schedule="every", signal=mode,
                               fixed_variance=control.pre_variance if mode == "shared" else None)
            for step in (1, 5):
                columns = {w:session_rv(run, step, window) for w, window in WINDOWS.items()}
                rows.append(pd.DataFrame(dict(seed=SEEDS, gamma=sign, depth=depth, signal=mode,
                                              rv_step=step, **columns)))
    paths = pd.concat(rows, ignore_index=True)
    paths.to_csv(HERE / "pairs.csv.gz", index=False, compression={"method":"gzip","mtime":0})
    all_rows, primary, changes = [], [], []
    for step, panel in paths.groupby("rv_step"):
        panel = panel.set_index(["depth", "signal", "seed"]).sort_index()
        contrasts = {}
        for mode in ("native", "shared", "opening"):
            def effect(depth):
                a = panel.loc[depth, mode]
                c = panel.loc[depth, "fixed"]
                assert np.array_equal(a.index, SEEDS) and a.index.equals(c.index)
                return a[list(WINDOWS)] - c[list(WINDOWS)]
            shallow, deep = effect(.5), effect(2.)
            values = dict(H2=(shallow["last"]-shallow["previous"])-(deep["last"]-deep["previous"]),
                          H1=shallow["day"]-deep["day"], H3=effect(1.)["day"])
            contrasts[mode] = values
            for hypothesis, v in values.items():
                result = paired_summary(v)
                result.update(lower_001=int((v < -.01).sum()), higher_001=int((v > .01).sum()))
                if hypothesis == "H3":
                    ci = binomtest(result["lower"], result["n"]).proportion_ci()
                    result.update(lower_fraction=result["lower"]/result["n"],
                                  lower_fraction_lo=ci.low, lower_fraction_hi=ci.high)
                all_rows.append(dict(hypothesis=hypothesis, step=step, signal=mode, **result))
        for mode in ("shared", "opening"):
            for hypo in ("H1", "H2", "H3"):
                diff = contrasts[mode][hypo] - contrasts["native"][hypo]
                change = dict(hypothesis=hypo, step=step, contrast=mode+"-native", **paired_summary(diff))
                change.update(lower_001=int((diff < -.01).sum()), higher_001=int((diff > .01).sum()))
                if hypo == "H3":
                    native_lower = contrasts["native"][hypo] < 0
                    mode_lower = contrasts[mode][hypo] < 0
                    change.update(became_lower=int((~native_lower & mode_lower).sum()),
                                  ceased_lower=int((native_lower & ~mode_lower).sum()))
                changes.append(change)
                if mode == "shared" and step == 1 and hypo in ("H2", "H3"):
                    primary.append(pd.DataFrame(dict(seed=SEEDS, contrast="sigma_"+hypo.lower(), value=diff.values)))
    pd.DataFrame(all_rows).to_csv(HERE / "levels.csv", index=False)
    pd.DataFrame(changes).to_csv(HERE / "changes.csv", index=False)
    pd.concat(primary, ignore_index=True).to_csv(HERE / "primary_seed.csv", index=False)
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2)+"\n")


if __name__ == "__main__":
    main()
