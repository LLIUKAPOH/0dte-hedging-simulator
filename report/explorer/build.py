"""Build the standalone v5 explorer from the archived results and one market replay.

From the repository root with v5 dependencies installed:
    python report/explorer/build.py [--check]
Prepared with OpenAI Codex (https://openai.com/codex/).
"""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V5 = ROOT / "v5"
sys.path.insert(0, str(V5))

from experiment import DEPTHS, SEEDS
from inference import mean_interval, realized_vols
from market import simulate_batch
from settings import fitted

WINDOWS = ("day", "previous", "last")
SCALE = 10**11


def read(name):
    with (V5 / "results" / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_data():
    """Use the same 64 scenarios as H1–H3. Keep only the first seed's minute paths."""
    reps = read("replications.csv")
    rows = {(int(r["gamma"]), float(r["depth"]), int(r["dynamic"]), int(r["seed"])): r
            for r in reps}
    if len(rows) != len(reps) or len(rows) != 2 * 2 * len(DEPTHS) * len(SEEDS):
        raise ValueError("Missing or duplicate replications")
    summaries = {(int(r["gamma"]), float(r["depth"]), r["window"]): r
                 for r in read("sensitivity.csv")}
    data = dict(seed=SEEDS[0], count=len(SEEDS), scale=SCALE, depths=DEPTHS, series={})
    fit, model, news = fitted()
    for gamma in (-1, 1):
        data["series"][gamma] = levels = []
        for depth in DEPTHS:
            level = dict(stats={}, replay=[])
            levels.append(level)
            for window in WINDOWS:
                fixed, active = (np.array([float(rows[gamma, depth, dynamic, s][window])
                                          for s in SEEDS]) for dynamic in (0, 1))
                delta = active - fixed
                saved = summaries[gamma, depth, window]
                effect = [float(saved[k]) for k in ("mean_pp", "ci95_low", "ci95_high")]
                np.testing.assert_allclose(mean_interval(delta), effect, atol=1e-12, rtol=0)
                level["stats"][window] = dict(fixed=fixed.mean(), active=active.mean(),
                                              mean=effect[0], lo=effect[1], hi=effect[2],
                                              lower=int((delta < 0).sum()))
            for dynamic in (0, 1):
                returns = simulate_batch(
                    [SEEDS[0]], depth, gamma, bool(dynamic), fit["minute_sigma"], 3,
                    seasonality=fit["seasonality"], volatility_model=model, news_pass=news
                )["returns"]
                # Store scaled log returns. The browser reconstructs each price
                # index from its own opening value of 100 and RV from squared returns.
                encoded = np.rint(returns * SCALE).astype(np.int64)
                row = rows[gamma, depth, dynamic, SEEDS[0]]
                for stream, tol in ((returns, 1e-9), (encoded / SCALE, 1e-7)):
                    calculated = realized_vols(stream)
                    for key in WINDOWS:
                        np.testing.assert_allclose(calculated[key][0], float(row[key]),
                                                   atol=tol, rtol=0)
                level["replay"].append(encoded[0].tolist())
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the export without writing")
    args = parser.parse_args()
    data = build_data()
    template = (HERE / "index.html.in").read_text(encoding="utf-8")
    if template.count("/*EXPERIMENT*/") != 1:
        raise ValueError("Missing data slot")
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False)
    html = template.replace("/*EXPERIMENT*/", payload).encode("utf-8")
    output = ROOT / "output/index.html"
    if args.check:
        if output.read_bytes() != html:
            raise SystemExit("Rebuild output/index.html with python report/explorer/build.py")
    else:
        output.write_bytes(html)
    print("Checked 30 paired estimates and 60 intraday paths against v5.")


if __name__ == "__main__":
    main()
