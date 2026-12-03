# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Option-free v5 moment matching on complete SPY sessions. Run with the project Python."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
V5 = HERE.parents[2] / "v5"
SOURCE_STUDY = HERE.parent / "news-response-calibration"
sys.path.insert(0, str(SOURCE_STUDY))
sys.path.insert(0, str(V5))
from data_audit import load_period
from market import simulate_batch
from settings import fitted
from support.validation import facts

FIT, VOLATILITY, NEWS_PASS = fitted()
BASE = dict(minute_sigma=FIT["minute_sigma"], client_factor=1.0, daily_log_sd=VOLATILITY["daily_log_sd"])
TRAIN = range(93410000, 93410256)
EVALUATION = {"published_64": range(20261122, 20261186), "separate_512": range(93420000, 93420512)}
TARGETS = ("mean_day_rv_pct", "acf1", "abs_acf1")
BOUNDS = ([0.1, 0.01], [3.0, 0.9])


def returns(params, seeds):
    spec = dict(VOLATILITY, daily_log_sd=params["daily_log_sd"])
    blocks = []
    for i in range(0, len(seeds), 64):
        batch = simulate_batch(seeds[i:i+64], 1, 0, False, params["minute_sigma"], version=1,
                               seasonality=FIT["seasonality"], volatility_model=spec,
                               news_pass=NEWS_PASS, client_factor=params["client_factor"])
        blocks.append(batch["returns"])
    return np.concatenate(blocks).reshape(-1, 390)


def measure(grid):
    moments = facts(grid, BASE["minute_sigma"])
    daily_rv = 100 * np.sqrt(np.square(grid).sum(axis=1))
    scaled = np.abs(grid) / np.sqrt(np.mean(grid**2, axis=1, keepdims=True))
    return {**{k: moments[k] for k in TARGETS},
            "day_rv_log_sd": float(np.log(daily_rv).std(ddof=1)),
            "abs_acf1_daily_scaled": float(np.corrcoef(scaled[:, :-1].ravel(), scaled[:, 1:].ravel())[0, 1])}


def fit(target):
    def residual(pair):
        params = dict(BASE, client_factor=pair[0], daily_log_sd=pair[1])
        obs = measure(returns(params, TRAIN))
        return [obs[k] - target[k] for k in ("acf1", "abs_acf1")]

    solver = least_squares(residual, [BASE["client_factor"], BASE["daily_log_sd"]],
                           bounds=BOUNDS, diff_step=1e-4, gtol=1e-9)
    if not solver.success:
        raise RuntimeError(solver.message)
    params = dict(BASE, client_factor=float(solver.x[0]), daily_log_sd=float(solver.x[1]))
    initial = measure(returns(params, TRAIN))
    ratio = target["mean_day_rv_pct"] / initial["mean_day_rv_pct"]
    params["minute_sigma"] *= float(np.clip(ratio, .25, 2.))
    fitted_moments = measure(returns(params, TRAIN))
    for k in ("acf1", "abs_acf1"):
        np.testing.assert_allclose(fitted_moments[k], initial[k], rtol=0, atol=2e-10)
    return {"params": params, "targets": target, "train_result": fitted_moments,
            "active_bounds_flow_and_log_sd": solver.active_mask.tolist(),
            "scale_at_bound": bool(ratio <= .25 or ratio >= 2.)}


def save_csv(name, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run():
    observations = []
    configs = {"v5": BASE}
    targets = {}
    for q in ("2023Q1", "2023Q2"):
        grid, dates = load_period(q)
        targets[q] = measure(grid)
        observations.append(dict(source="SPY", sample=q, days=len(dates), **targets[q]))
        result = fit(targets[q])
        result.update(training_quarter=q, days=len(dates), dates=[dates[0], dates[-1]],
                      seeds=[TRAIN.start, TRAIN.stop-1], base=BASE)
        (HERE / f"fit_{q}.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
        configs[q] = result["params"]
        observations.append(dict(source=f"fit_{q}", sample="training_256", days=3*len(TRAIN),
                                 **result["train_result"]))
        print(q, result["params"], flush=True)

    gaps = []
    for sample, seeds in EVALUATION.items():
        metrics = {label: measure(returns(params, seeds)) for label, params in configs.items()}
        for label, values in metrics.items():
            observations.append(dict(source=label if label == "v5" else f"fit_{label}",
                                     sample=sample, days=3*len(seeds), **values))
        for fit_quarter in targets:
            for reference_quarter in targets:
                if reference_quarter < fit_quarter:
                    continue
                for k in TARGETS:
                    target = targets[reference_quarter][k]
                    old, new = metrics["v5"][k], metrics[fit_quarter][k]
                    old_gap, new_gap = abs(old-target), abs(new-target)
                    gaps.append(dict(calibration=fit_quarter, reference=reference_quarter, sample=sample,
                                     metric=k, SPY=target, v5=old, calibrated=new, gap_before=old_gap,
                                     gap_after=new_gap, reduction_pct=100*(1-new_gap/old_gap)))
        if sample == "published_64":
            with (SOURCE_STUDY/"results/validation.csv").open() as f:
                archived = {r["market"]: r for r in csv.DictReader(f)}
            for obs, name in [(metrics["v5"], "candidate"), (targets["2023Q2"], "SPY_Q2_2023")]:
                for k, col in zip(TARGETS, ("day_RV_pct", "acf1", "abs_acf1")):
                    np.testing.assert_allclose(obs[k], float(archived[name][col]), atol=1e-11, rtol=0)
    save_csv("moments.csv", observations)
    save_csv("gaps.csv", gaps)


if __name__ == "__main__":
    run()
