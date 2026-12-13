# OpenAI Codex (https://openai.com/codex/).
"""Paired rolling price paths with a locally frozen hedge. Generated with OpenAI Codex."""
import argparse
import csv
import ctypes
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory, NamedTemporaryFile
from unittest.mock import patch

import numpy as np
from scipy.stats import t as student_t

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / "hedge-frequency-and-rv/h3-schedule-grid-replication"
spec = spec_from_file_location("signed_grid", HERE.parents[1] / "hedge-frequency-and-rv/h3-signed-rv-depth/run.py")
signed = module_from_spec(spec)
spec.loader.exec_module(signed)
import market_frequency as market

SEEDS = tuple(range(48_000_000, 48_000_256))
DEPTHS, SIGNS, SCHEDULES = signed.DEPTHS, signed.SIGNS, signed.STEPS
HORIZONS = np.arange(1, 17)
M = market.MINUTES


@cache
def kernel(library):
    absolute = ctypes.CDLL(str(library))
    model = absolute.freeze_measure
    ptr = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
    integer, real = ctypes.c_int, ctypes.c_double
    model.argtypes = [integer, integer, real, real, real, ptr, ptr, ptr,
                      integer, integer, integer, integer, ptr]
    model.restype = None
    return model


def active_market(seeds, depth, sign, hedge):
    """Use the original price path, including all 390 warm-up returns."""
    move_tape = np.empty((len(seeds), market.DAYS * M))
    minute = 0
    clearing = market._clearing_orders

    def record(intercept, slopes, orders):
        nonlocal minute
        move, fills = clearing(intercept, slopes, orders)
        move_tape[:, minute] = move
        minute += 1
        return move, fills

    with patch.object(market, "_clearing_orders", record):
        output = signed.grid.frequency.checked_batch(seeds, hedge, signed.params(depth, sign))
    if minute != 4*M:
        raise ValueError("Incomplete reference path")
    np.testing.assert_array_equal(move_tape[:, M:], output["returns"].reshape(len(seeds), -1))
    return move_tape, output["hedge_flow"]


def measure(library, depth, sign, hedge, moves, flow, days=(1, 3), starts=(0, 374)):
    sigma = signed.params(depth, sign)["minute_sigma"]
    weights = market.BASE_FLOW*depth/sigma*np.linspace(.7, 1.3, 40)/40
    reaction = np.average(np.linspace(.55, .95, 40), weights=weights)
    alpha = 2/(1 + np.linspace(3., 30., 20))
    out = np.empty((len(moves), 16, 2))
    kernel(library)(len(moves), hedge, sigma, 1/weights.sum(), reaction, moves, flow,
                    alpha, *days, *starts, out)
    if not np.isfinite(out).all() or np.min(out[:, :, 0]) < -1e-12:
        raise ArithmeticError("Invalid branch metrics")
    return out


def check_branches(library):
    # The oracle retains all 100 agents' cash/inventories, EWMA and original equations.
    # It zeros dealer market orders only in the chosen window, before the call auction.
    seeds = [SEEDS[0], SEEDS[-1]]
    for d, sign, hedge, day, start in ((.5,-1,1,1,374), (.5,1,3,2,34),
                                       (1.,-1,5,2,32), (12.,1,15,3,0), (1.,1,15,3,361)):
        moves, flow = active_market(seeds, d, sign, hedge)
        params = signed.params(d, sign)
        counter = 0
        begin = day*M+start
        clearing = market._clearing_orders

        def stop_dealers(intercept, slopes, orders):
            nonlocal counter
            if begin <= counter < begin+16:
                orders = orders.copy()
                orders[:, -20:] = 0.
            counter += 1
            return clearing(intercept, slopes, orders)

        with patch.object(market, "_clearing_orders", stop_dealers):
            fixed = signed.grid.frequency.checked_batch(seeds, hedge, params)["returns"][:, day-1, start:start+16]
        base = moves[:, begin:begin+16]
        expected = 100*np.expm1(np.cumsum(base-fixed, axis=1))
        actual = measure(library, d, sign, hedge, moves, flow, (day,day), (start,start))
        np.testing.assert_allclose(actual[:, :, 1], expected, atol=2e-11, rtol=0)
        np.testing.assert_allclose(actual[:, :, 0], np.abs(expected), atol=2e-11, rtol=0)
        first_hedge = (-start) % hedge
        np.testing.assert_array_equal(actual[:, :first_hedge], 0.)
        if start == 0:
            separate = [measure(library, d, sign, hedge, moves, flow, (day, day), (i, i))
                        for i in range(375)]
            grouped = measure(library, d, sign, hedge, moves, flow, (day, day), (0, 374))
            np.testing.assert_allclose(grouped, np.mean(separate, axis=0), atol=1e-13, rtol=1e-11)


def simulate(library, depth, sign, hedge):
    outputs, minute_rv = [], []
    for start in range(0, len(SEEDS), 64):
        seeds = SEEDS[start:start+64]
        moves, flow = active_market(seeds, depth, sign, hedge)
        minute_rv.extend(signed.mean_rv(moves[:, M:].reshape(-1, 3, M), 1))
        outputs.append(measure(library, depth, sign, hedge, moves, flow))
    return depth, sign, hedge, np.concatenate(outputs), np.array(minute_rv)


def save(all_values):
    with NamedTemporaryFile("wb", dir=HERE, delete=False) as output:
        np.savez_compressed(output, depth=DEPTHS, gamma=SIGNS, hedge=SCHEDULES, seed=SEEDS,
                            horizon=HORIZONS, mean_abs_pct=all_values[..., 0], mean_signed_pct=all_values[..., 1])
    Path(output.name).replace(HERE / "freeze_seeds.npz")
    critical = student_t.ppf(.975, len(SEEDS)-1)
    with NamedTemporaryFile("w", newline="", dir=HERE, delete=False) as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("depth","gamma","hedge","horizon","n","mean_abs_pct","abs_ci_low","abs_ci_high",
                         "median_abs_pct","abs_q025","abs_q975","mean_signed_pct","signed_ci_low","signed_ci_high"))
        for di, d in enumerate(DEPTHS):
            for gi, g in enumerate(SIGNS):
                for si, schedule in enumerate(SCHEDULES):
                    for j, horizon in enumerate(HORIZONS):
                        values = all_values[di, gi, si, :, j, :]
                        means = values.mean(axis=0)
                        width = critical*values.std(axis=0, ddof=1)/np.sqrt(len(values))
                        low, high = means-width, means+width
                        q = np.quantile(values[:, 0], [.5, .025, .975])
                        writer.writerow((d,g,schedule,horizon,len(values),means[0],low[0],high[0],
                                         *q,means[1],low[1],high[1]))
    Path(output.name).replace(HERE / "freeze_summary.csv")


def run(workers):
    previous = {}
    with (PREVIOUS / "pairs.csv").open() as file:
        for r in csv.DictReader(file):
            if r["clock"] == "open" and r["rv_minutes"] == "1":
                for h in SCHEDULES:
                    previous[float(r["depth"]), int(r["gamma"]), h, int(r["seed"])] = float(r[f"rv_{h}"])
    all_values = np.empty((len(DEPTHS), len(SIGNS), len(SCHEDULES), len(SEEDS), 16, 2))
    with TemporaryDirectory() as tmp:
        library = Path(tmp)/"freeze.so"
        cmd = ["c++", "-std=c++17", "-O3", "-shared", "-fPIC", str(HERE/"freeze_kernel.cpp"), "-o", str(library)]
        if sys.platform == "darwin":
            cmd.extend(["-framework", "Accelerate"])
        subprocess.run(cmd, check=True)
        check_branches(library)
        print("Reference branch checks passed", flush=True)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            jobs = [pool.submit(simulate, library, d,g,h) for d in DEPTHS for g in SIGNS for h in SCHEDULES]
            for i, future in enumerate(as_completed(jobs), 1):
                d,g,h,values,rv = future.result()
                np.testing.assert_allclose(rv, [previous[d,g,h,s] for s in SEEDS], rtol=0, atol=1e-13)
                all_values[DEPTHS.index(d), SIGNS.index(g), SCHEDULES.index(h)] = values
                if i%16 == 0:
                    print(f"{i}/{len(jobs)} depth/sign/schedule blocks", flush=True)
    save(all_values)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    run(args.workers)
