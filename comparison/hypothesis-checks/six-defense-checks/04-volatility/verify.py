# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Independently implement the changed decision in v5's full 100-agent accounting loop.

This audit instruments a temporary function in memory; it never writes the base model.
"""
import inspect
import json
from pathlib import Path

import numpy as np
import pandas as pd
from hedge_rules import FIT, MODEL, PASS, SIGMA, _tapes, simulate
import market

HERE = Path(__file__).resolve().parent
BAND_DIR = HERE.parent/"06-threshold"


def change_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError("Expected a unique v5 instrument point: " + old)
    return source.replace(old, new)


def instrument():
    source = inspect.getsource(market.simulate_batch)
    source = change_once(source, "audit=False):","audit=False, signal='native', tape=None, band=None):")
    source = change_once(source, "    for day in range(DAYS):",
                         "    signal_used = np.empty((n,DAYS,MINUTES))\n"
                         "    residual = np.empty((n,DAYS,MINUTES-1))\n"
                         "    for day in range(DAYS):\n"
                         "        opening = tape[:,day,0] if signal == 'shared' else variance.copy()")
    source = change_once(source, "np.sqrt(variance)*annual_scale)", "np.sqrt(opening)*annual_scale)")
    source = change_once(source, "            z = innovations", 
                         "            signal_used[:,day,m] = variance\n            z = innovations")
    source = change_once(source, "w = np.sqrt(variance*(MINUTES-m))",
                         "v = tape[:,day,m] if signal == 'shared' else (opening if signal == 'opening' else variance)\n"
                         "                w = np.sqrt(v*(MINUTES-m))")
    source = change_once(source, "hedges = -delta[:,None]*units-holdings[:,dealers]",
                         "hedges = -delta[:,None]*units-holdings[:,dealers]\n"
                         "                if band is not None:\n"
                         "                    hedges[np.abs(hedges.sum(axis=1)) <= band] = 0.")
    source = change_once(source, "            if day:\n                slot =",
                         "            if m < MINUTES - 1:\n"
                         "                wpost = np.sqrt(variance*(MINUTES-1-m))\n"
                         "                new_delta = _NORMAL_CDF((log_s-log_k)/wpost + .5*wpost)\n"
                         "                residual[:,day,m] = np.abs((holdings[:,dealers]+units*new_delta[:,None]).sum(axis=1))\n"
                         "            if day:\n                slot =")
    source = change_once(source, "return dict(metrics,cash_error=", "return dict(metrics,variance=signal_used,residual=residual,cash_error=")
    namespace = dict(vars(market))
    exec(compile(source,"<in-memory full v5 verification>", "exec"), namespace)
    return namespace["simulate_batch"]


def verify_primary_panels():
    paths = pd.read_csv(HERE / "pairs.csv.gz")
    assert len(paths) == 256 * 4 * 3 * 2
    panel = paths.query("rv_step == 1").set_index(["gamma","depth","signal","seed"]).sort_index()
    deltas = {}
    for mode in ("native", "shared"):
        effects = []
        for depth in (.5, 2.):
            a = panel.loc[-1,depth,mode]
            c = panel.loc[-1,depth,"fixed"]
            effects.append((a["last"] - a["previous"]) - (c["last"] - c["previous"]))
        deltas["sigma_h2",mode] = effects[0] - effects[1]
        deltas["sigma_h3",mode] = panel.loc[1,1.,mode].day - panel.loc[1,1.,"fixed"].day
    primary = pd.read_csv(HERE / "primary_seed.csv").set_index(["contrast","seed"]).sort_index()
    for key in ("sigma_h2","sigma_h3"):
        expected = deltas[key,"shared"] - deltas[key,"native"]
        assert primary.loc[key].index.equals(expected.index)
        np.testing.assert_allclose(primary.loc[key].value, expected, atol=1e-13, rtol=0)

    band = pd.read_csv(BAND_DIR / "pairs.csv.gz").set_index(["gamma","schedule","seed"]).sort_index()
    primary = pd.read_csv(BAND_DIR / "primary_seed.csv").set_index(["contrast","seed"]).sort_index()
    assert len(band) == 256 * 2 * 3
    for sign, tag in ((-1,"negative"), (1,"positive")):
        expected = band.loc[sign,"threshold"].rv5 - band.loc[sign,"timer3"].rv5
        got = primary.loc["band_rv5_" + tag]
        assert got.index.equals(expected.index)
        np.testing.assert_allclose(got.value, expected, atol=1e-13, rtol=0)


def main():
    verify_primary_panels()
    full = instrument()
    seeds = (117, 119, 123, 97361002, 97361003)
    tapes = _tapes(seeds)
    bands = json.loads((BAND_DIR/"locked_bands.json").read_text())["bands"]
    matrices = {"04-volatility":[], "06-threshold":[]}
    for depth, sign in ((.5,-1), (2,-1), (1,1), (1,-1)):
        params = dict(seeds=seeds, depth=depth, gamma_sign=sign, minute_sigma=SIGMA,
                      seasonality=FIT["seasonality"], volatility_model=MODEL, news_pass=PASS)
        fixed = full(**params, rebalance=False)
        tape = simulate(tapes, depth, sign, schedule="fixed").pre_variance
        np.testing.assert_allclose(fixed["variance"], tape, atol=1e-14, rtol=0)
        variants = []
        if (depth,sign) != (1,-1):
            variants += [("04-volatility", name, "every", None) for name in ("shared", "opening")]
        if depth == 1:
            variants += [("06-threshold", "native", "threshold", bands[str(sign)])]
        for folder, signal, schedule, band in variants:
            expected = full(**params, rebalance=True, signal=signal, band=band,
                            tape=fixed["variance"] if signal=="shared" else None)
            got = simulate(tapes, depth, sign, schedule=schedule, signal=signal, threshold=band,
                           fixed_variance=tape if signal=="shared" else None)
            errors = {}
            for key, other, tolerance in (("returns",got.returns[:,1:],1e-10),
                                          ("hedge_flow",got.flow[:,1:],1e-5),
                                          ("variance",got.pre_variance,1e-14),
                                          ("residual",got.post_error,1e-5)):
                errors[key] = float(np.max(np.abs(expected[key] - other)))
                assert errors[key] < tolerance, (key, errors)
            np.testing.assert_array_equal(np.abs(expected["hedge_flow"]) > 1e-9, np.abs(got.flow[:,1:]) > 1e-9)
            matrices[folder].append(dict(depth=depth,sign=sign,signal=signal,schedule=schedule,**errors))
    for folder, rows in matrices.items():
        pd.DataFrame(rows).to_csv(HERE.parent/folder/"full_agent_audit.csv", index=False)


if __name__ == "__main__":
    main()
